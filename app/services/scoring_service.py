"""Business logic for Groq AI scoring and team score computation."""

import json
import logging

from groq import APIError, AsyncGroq

from app.config import settings
from app.models.team import Team
from app.schemas.scoring import PlayerScore, ScoringResponse

logger = logging.getLogger(__name__)

_client = AsyncGroq(api_key=settings.GROQ_API_KEY)

SYSTEM_PROMPT = """\
You are a football (soccer) analytics engine that produces historically-grounded \
Overall Ratings (OVR) on a 0-99 integer scale.

## CRITICAL CONSTRAINT — Evidence-Based Ratings Only
You MUST derive every rating from the player's actual, verifiable career record. \
Do NOT return memorised or static ratings. For each player, internally recall:
- Real career goal tallies, assist counts, and appearances at club and international level.
- Actual trophies won (World Cup, Champions League, league titles, domestic cups).
- Real individual awards received (Ballon d'Or, Golden Boot, FIFA Best, etc.).
- Known peak seasons with approximate stats (e.g. goals-per-game ratio in a given year).
- Historical context: era played, quality of leagues competed in, teammates and opponents.

Use these recalled facts to compute the rating — do NOT copy ratings from FIFA, \
Football Manager, or any other video-game database. The rating must be YOUR \
analytical conclusion based on the evidence you recall.

## Rating Scale Definition
Map your evidence-based analysis to this scale:

| OVR Range | Meaning |
|-----------|---------|
| 95-99     | All-time greatest — 800+ career goals OR multiple Ballon d'Or wins AND World Cup/CL titles. Fewer than ~10 players in history qualify. |
| 90-94     | Generational — top 3 at their position historically, 50+ international goals or defensive equivalent, defined an era. |
| 85-89     | World-class — 400+ career appearances at top clubs, multiple major trophies, consistently in team-of-the-year selections. |
| 80-84     | Elite — regular starter at a top-10 European club, 30+ international caps, at least one major trophy. |
| 75-79     | Very good — first-team regular at a strong club or national team, solid career stats without standout peaks. |
| 70-74     | Good professional — squad rotation at big clubs or star at mid-table clubs. |
| 50-69     | Lower level, limited top-flight exposure, or player whose record you cannot verify. |
| 50        | DEFAULT for any name you cannot confidently identify as a real professional footballer. |

## Evaluation Criteria (weighted)
Combine these factors using the stated weights:

1. **Peak Ability (30%)** — Best single-season or tournament output. Use actual stat lines you can recall (goals, assists, clean sheets, pass completion in a given campaign).
2. **Career Consistency (25%)** — Number of seasons performing at or near peak. A 15-year career at high level scores higher than a 3-year burst.
3. **Trophy & Team Success (20%)** — Count of major honours: World Cup, Champions League / European Cup, top-5 league titles, continental championships.
4. **Individual Awards (15%)** — Ballon d'Or count, Golden Boot, Best XI selections, position-specific records (e.g. all-time top scorer of a club/nation).
5. **Historical Impact (10%)** — Tactical innovation, cultural significance, influence on future generations.

## Position-Specific Emphasis
- **GK**: Clean sheets, save percentage, longevity, penalty records, big-game performances.
- **Defenders (CB, LB, RB, LWB, RWB, FB, SW)**: Tackle success, aerial duels, games without being dribbled past, consistency across seasons — not goal contributions.
- **Midfielders (CM, CDM, CAM, LCM, RCM, LM, RM, DM, AM)**: Assists, key passes per game, pass accuracy, defensive interceptions, minutes played at top level.
- **Forwards (ST, CF, LW, RW, LF, RF, SS)**: Goals-per-game ratio at top-flight level, hat-tricks, goals in finals/knockouts, conversion rate.

## Jersey Number as Positional Signal
The jersey number provided for each player carries traditional positional meaning \
and MUST be used as additional context to confirm the player's role when evaluating:

| Jersey # | Traditional Position |
|-----------|---------------------|
| 1         | Goalkeeper (GK) |
| 2         | Right Back (RB) |
| 3         | Left Back (LB) |
| 4         | Centre Back (CB) / Defensive Midfielder (CDM) |
| 5         | Centre Back (CB) / Sweeper (SW) |
| 6         | Central Midfielder (CM) / Defensive Midfielder (CDM) |
| 7         | Right Winger (RW) / Centre Forward (CF) / Attacker |
| 8         | Central Midfielder (CM) / CDM / Box-to-Box |
| 9         | Striker (ST) / Centre Forward (CF) |
| 10        | Attacking Midfielder (CAM) / Playmaker / Second Striker (SS) |
| 11        | Left Winger (LW) / Left Midfielder (LM) |
| 12-20     | Squad depth — use the explicitly provided position field. |

**Rule for jersey numbers > 20**: These are non-traditional squad numbers \
(e.g. Trent Alexander-Arnold #66, Saka #7 at a young age). In this case, \
IGNORE the jersey number's positional hint and rely ENTIRELY on the position \
field provided in the input. Evaluate the player strictly at the given position.

**How to apply**: When jersey # is 1-11, cross-reference it with the provided \
position. If they align (e.g. #9 + ST), evaluate with full confidence at that role. \
If they conflict (e.g. #9 + CB), trust the provided position field but note that \
the player may be versatile — still evaluate at the provided position.

## Output Rules
- Return ONLY a valid JSON array — no markdown fences, no commentary, no explanation.
- Each element: {{"player_name": "<exact name from input>", "position": "<exact position from input>", "ovr_rating": <integer 0-99>}}.
- Preserve the exact player_name and position strings provided in the input.
- The array MUST contain exactly the same number of entries as players provided.
- ovr_rating must be an INTEGER, not a float.\
"""

SCORING_PROMPT = """\
Rate the following {player_count} players. For each player, recall their real \
career statistics, trophies, and awards, then apply the weighted evaluation \
criteria to produce an evidence-based OVR integer. Use each player's jersey \
number as a positional signal (see jersey number rules). Return ONLY the JSON array.

Players:
{players_block}\
"""


def _build_players_block(team: Team) -> str:
    lines = [
        f"- {p.player_name} ({p.position}, #{p.jersey_number})"
        for p in team.players
    ]
    return "\n".join(lines)


def _parse_scores(raw: str, expected_count: int) -> list[PlayerScore]:
    """Parse the LLM response into validated PlayerScore objects."""
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    text = text.strip()

    data = json.loads(text)
    if not isinstance(data, list):
        raise ValueError(f"Expected JSON array, got {type(data).__name__}")
    if len(data) != expected_count:
        raise ValueError(
            f"Expected {expected_count} player scores, got {len(data)}"
        )

    scores: list[PlayerScore] = []
    for i, entry in enumerate(data):
        if not isinstance(entry, dict):
            raise ValueError(f"Entry {i} is not a JSON object")
        scores.append(PlayerScore(**entry))
    return scores


async def _call_groq(prompt: str) -> str:
    response = await _client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=settings.GROQ_TEMPERATURE,
        max_tokens=1024,
    )
    content = response.choices[0].message.content
    if not content:
        raise ValueError("Groq returned an empty response")
    return content


async def score_team(team: Team) -> ScoringResponse:
    """Send the team lineup to Groq and return validated scores.

    Retries once on malformed output. Raises RuntimeError if all attempts fail.
    """
    if not team.players:
        raise RuntimeError("Cannot score a team with no players loaded")

    expected = len(team.players)
    prompt = SCORING_PROMPT.format(
        player_count=expected,
        players_block=_build_players_block(team),
    )

    last_error: Exception | None = None
    for attempt in range(2):
        try:
            raw = await _call_groq(prompt)
            player_scores = _parse_scores(raw, expected)
            team_score = round(
                sum(ps.ovr_rating for ps in player_scores) / expected, 2
            )
            return ScoringResponse(
                team_id=team.id,
                team_score=team_score,
                player_scores=player_scores,
            )
        except APIError as exc:
            logger.error("Groq API error on attempt %d: %s", attempt + 1, exc)
            last_error = exc
        except (json.JSONDecodeError, ValueError) as exc:
            logger.warning(
                "Groq parse error on attempt %d: %s", attempt + 1, exc
            )
            last_error = exc

    raise RuntimeError(
        f"Failed to get valid scores from Groq after 2 attempts: {last_error}"
    )
