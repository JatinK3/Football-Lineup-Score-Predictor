# Football Lineup Score Predictor (AI)

## 1. Project Overview

Users build their dream football lineup of 11 players (all-time, no restrictions) through a Streamlit dashboard. The backend receives the lineup, calls a Groq LLM to estimate each player's career OVR (overall rating), computes a composite team score, and persists everything in Postgres for a global leaderboard.

**Core Flow:**
```
User (Streamlit) --> Submit Playing 11 --> FastAPI Backend --> Groq AI Scoring --> Team Score --> Store in Postgres --> Leaderboard
```

## 2. Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend Framework | FastAPI (Python 3.11+) |
| Frontend | Streamlit |
| Database | PostgreSQL (via SQLAlchemy + asyncpg) |
| AI/Scoring | Groq API (LLM-based player evaluation) |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Environment | python-dotenv / `.env` files |
| Containerization | Docker + docker-compose (optional) |

## 3. Core Features

1. **Player Lineup Submission** -- Users select 11 players, each defined as `{player_name, position, jersey_number}`.
2. **AI Score Generation** -- Backend sends the lineup to a Groq model which returns an estimated career OVR rating per player.
3. **Team Score Computation** -- Individual OVR ratings are aggregated into a single team score.
4. **Persistent Storage** -- Teams, players, scores, and user associations are stored in Postgres.
5. **Leaderboard** -- Global ranking of all submitted teams by team score.
6. **User Dashboard** -- Streamlit UI for lineup creation, score viewing, and leaderboard browsing.

## 4. Data Model Overview

### Users
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| username | VARCHAR(50) | Unique |
| email | VARCHAR(100) | Unique |
| created_at | TIMESTAMP | Default now() |

### Teams
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| user_id | UUID | FK -> users.id |
| team_name | VARCHAR(100) | Optional display name |
| team_score | FLOAT | Composite score from AI |
| created_at | TIMESTAMP | Default now() |

### TeamPlayers
| Column | Type | Notes |
|--------|------|-------|
| id | UUID | Primary key |
| team_id | UUID | FK -> teams.id (CASCADE) |
| player_name | VARCHAR(100) | |
| position | VARCHAR(20) | GK, CB, LB, RB, LWB, RWB, FB, SW, CM, CDM, CAM, LCM, RCM, LM, RM, DM, AM, ST, CF, LW, RW, LF, RF, SS |
| jersey_number | INTEGER | 1-99 |
| ovr_rating | FLOAT | AI-estimated career OVR |

### Relationships
```
User  1 --- * Team
Team  1 --- 11 TeamPlayer
```

Leaderboard is a **query view** over `teams` ordered by `team_score DESC`, joined with `users` for display.

## 5. Project Architecture Guidelines

### Directory Structure
```
football-lineup-score-predictor/
├── CLAUDE.md
├── .env.example
├── requirements.txt
├── docker-compose.yml          # Postgres + app (optional)
├── alembic/                    # DB migrations
│   └── versions/
├── alembic.ini
├── app/                        # FastAPI backend
│   ├── main.py                 # App entrypoint, lifespan, CORS
│   ├── config.py               # Settings via pydantic-settings
│   ├── database.py             # SQLAlchemy engine + session
│   ├── models/                 # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── team.py
│   │   └── team_player.py
│   ├── schemas/                # Pydantic request/response schemas
│   │   ├── user.py
│   │   ├── team.py
│   │   └── scoring.py
│   ├── routers/                # API route modules
│   │   ├── users.py
│   │   ├── teams.py
│   │   ├── scoring.py
│   │   └── leaderboard.py
│   └── services/               # Business logic
│       ├── scoring_service.py  # Groq API calls + score computation
│       └── team_service.py     # Team CRUD operations
├── frontend/                   # Streamlit app
│   └── app.py
└── tests/
    ├── conftest.py
    ├── test_teams.py
    └── test_scoring.py
```

### Key Principles
- **Separation of concerns**: Routers handle HTTP, services handle logic, models handle persistence.
- **No business logic in routers** -- routers call service functions and return their results.
- **Async throughout** -- use `async def` for all endpoints and DB operations (asyncpg).
- **Config via environment** -- all secrets (DB URL, Groq API key) come from `.env`, never hardcoded.

## 6. Coding Standards

- **Python 3.11+** -- use modern syntax (type unions with `|`, `match` where appropriate).
- **Type hints on all function signatures** -- parameters and return types.
- **Pydantic v2 models** for all request/response schemas -- use `model_config` not `class Config`.
- **SQLAlchemy 2.0 style** -- use `Mapped`, `mapped_column`, `DeclarativeBase`.
- **Naming**: snake_case for variables/functions, PascalCase for classes, UPPER_SNAKE for constants.
- **Imports**: stdlib first, third-party second, local third. One blank line between groups.
- **Error handling**: raise `HTTPException` with specific status codes. Use custom exception handlers for domain errors.
- **No wildcard imports** (`from module import *`).
- **Keep functions short** -- a function doing more than one thing should be split.

## 7. API Design Principles

### Base URL: `/api/v1`

### Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/users/` | Register a new user |
| GET | `/users/{user_id}` | Get user profile |
| POST | `/teams/` | Submit a new 11-player lineup |
| GET | `/teams/{team_id}` | Get team details with players and score |
| GET | `/users/{user_id}/teams` | List all teams for a user |
| POST | `/scoring/evaluate` | Score a lineup (called internally or directly) |
| GET | `/leaderboard/` | Get ranked list of teams (paginated) |

### Conventions
- Return proper HTTP status codes: `201` for creation, `404` for not found, `422` for validation errors.
- Paginate list endpoints with `skip` and `limit` query params (default `limit=20`).
- All responses follow a consistent shape -- return the resource directly (FastAPI's `response_model`).
- Validate lineup has exactly 11 players before processing.
- Validate positions against the `Position` StrEnum defined in `app/schemas/team.py`.
- Jersey numbers must be integers between 1 and 99.

### Groq Integration
- Use the Groq Python SDK (`groq`).
- Send a structured prompt containing all 11 players with name and position.
- Ask the model to return a JSON object with per-player OVR ratings (0-99 scale).
- Parse and validate the response. Retry once on malformed output.
- Compute `team_score` as the average of all 11 OVR ratings.

## 8. Instructions for AI Agents

### Before Writing Code
1. Read this file completely.
2. Check existing code to understand current state -- never duplicate what already exists.
3. Understand the data flow: User -> API -> Groq -> Score -> DB -> Leaderboard.

### When Writing Code
- Follow the directory structure above. Place files in the correct module.
- Always add type hints and use Pydantic schemas for validation.
- Use `async` / `await` for all I/O (database queries, Groq API calls).
- Write Alembic migrations for any model changes -- do not modify the DB schema by hand.
- Never hardcode API keys, DB credentials, or secrets. Use `app/config.py` settings.
- When adding a new endpoint: create the schema, write the service function, then the router.
- Keep router files thin -- delegate to services.

### When Modifying Code
- Prefer editing existing files over creating new ones.
- Do not refactor or restyle code you are not actively changing.
- Run existing tests before and after changes to avoid regressions.

### Testing
- Use `pytest` with `httpx.AsyncClient` for endpoint tests.
- Use a test database (separate from dev) -- configure via `TEST_DATABASE_URL` env var.
- Mock Groq API calls in tests -- do not make real API calls in CI.

### Environment Variables Required
```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/football_lineup
GROQ_API_KEY=gsk_...
```

### Common Pitfalls to Avoid
- Submitting a team with fewer or more than 11 players -- always validate.
- Not handling Groq API rate limits or malformed responses.
- Forgetting to add CASCADE on team -> team_players FK (deleting a team must delete its players).
- Using sync SQLAlchemy calls in async context.
