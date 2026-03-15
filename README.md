# Football Lineup Score Predictor (AI)

Build your all-time dream football XI and let AI rate your squad. Pick any 11 players from history, submit your lineup, and get FIFA-style OVR ratings powered by Groq LLMs. Compete on a global leaderboard.

```
User (Streamlit) --> Submit Playing 11 --> FastAPI Backend --> Groq AI Scoring --> Team Score --> Postgres --> Leaderboard
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (Python 3.11+) |
| Frontend | Streamlit |
| Database | PostgreSQL (SQLAlchemy + asyncpg) |
| AI Scoring | Groq API (LLM-based player evaluation) |
| Migrations | Alembic |
| Validation | Pydantic v2 |

## Prerequisites

- Python 3.11+
- Docker & Docker Compose
- A [Groq API key](https://console.groq.com/keys)

## Quick Start

```bash
# 1. Clone the repo
git clone <repo-url>
cd football-lineup-score-predictor

# 2. Run everything (Postgres + Backend + Frontend)
chmod +x start.sh
./start.sh all
```

The script handles venv creation, dependency install, Postgres startup, migrations, and launches both servers.

## Manual Setup

### 1. Environment

```bash
cp .env.example .env
```

Edit `.env` and set your Groq API key:

```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/football_lineup
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
```

### 2. Dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Database

```bash
# Start Postgres
docker compose up -d db

# Run migrations
alembic revision --autogenerate -m "initial tables"
alembic upgrade head
```

### 4. Run the Servers

```bash
# Backend only (port 8000)
./start.sh backend

# Frontend only (port 8501)
./start.sh frontend

# Both
./start.sh all
```

Or run manually:

```bash
uvicorn app.main:app --reload --port 8000
streamlit run frontend/app.py --server.port 8501
```

## API Documentation

Once the backend is running:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

## API Endpoints

All endpoints are under `/api/v1`.

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/users/` | Register a new user |
| `GET` | `/users/{user_id}` | Get user profile |
| `PATCH` | `/users/{user_id}` | Update user |
| `DELETE` | `/users/{user_id}` | Delete user |
| `POST` | `/teams/` | Submit a new 11-player lineup |
| `GET` | `/teams/{team_id}` | Get team with players and scores |
| `GET` | `/teams/user/{user_id}` | List user's teams (paginated) |
| `PATCH` | `/teams/{team_id}` | Update team name |
| `DELETE` | `/teams/{team_id}` | Delete team |
| `POST` | `/scoring/evaluate` | Score a team via Groq AI |
| `GET` | `/leaderboard/` | Global rankings (paginated) |

## Example Requests

### Register a user

```bash
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{"username": "ronaldo_fan99", "email": "fan@example.com"}'
```

Response (`201`):
```json
{
  "id": "a1b2c3d4-...",
  "username": "ronaldo_fan99",
  "email": "fan@example.com",
  "created_at": "2026-03-15T12:00:00"
}
```

### Submit a team

Replace `USER_ID` with the UUID from the registration response:

```bash
curl -X POST http://localhost:8000/api/v1/teams/ \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USER_ID",
    "team_name": "Legends XI",
    "players": [
      {"player_name": "Gianluigi Buffon", "position": "GK", "jersey_number": 1},
      {"player_name": "Cafu", "position": "RB", "jersey_number": 2},
      {"player_name": "Franco Baresi", "position": "CB", "jersey_number": 6},
      {"player_name": "Paolo Maldini", "position": "CB", "jersey_number": 3},
      {"player_name": "Roberto Carlos", "position": "LB", "jersey_number": 4},
      {"player_name": "Zinedine Zidane", "position": "CAM", "jersey_number": 5},
      {"player_name": "Xavi Hernandez", "position": "CM", "jersey_number": 8},
      {"player_name": "Andrea Pirlo", "position": "CDM", "jersey_number": 21},
      {"player_name": "Lionel Messi", "position": "RW", "jersey_number": 10},
      {"player_name": "Cristiano Ronaldo", "position": "LW", "jersey_number": 7},
      {"player_name": "Ronaldo Nazario", "position": "ST", "jersey_number": 9}
    ]
  }'
```

Response (`201`): Returns the team with all players (scores are `null` until evaluated).

### Score a team

Replace `TEAM_ID` with the UUID from the team creation response:

```bash
curl -X POST http://localhost:8000/api/v1/scoring/evaluate \
  -H "Content-Type: application/json" \
  -d '{"team_id": "TEAM_ID"}'
```

Response (`200`):
```json
{
  "team_id": "TEAM_ID",
  "team_score": 91.45,
  "player_scores": [
    {"player_name": "Lionel Messi", "position": "RW", "ovr_rating": 96},
    {"player_name": "Cristiano Ronaldo", "position": "LW", "ovr_rating": 95},
    ...
  ]
}
```

### View the leaderboard

```bash
curl http://localhost:8000/api/v1/leaderboard/?limit=10
```

### Get a user's teams

```bash
curl http://localhost:8000/api/v1/teams/user/USER_ID?skip=0&limit=10
```

## Project Structure

```
football-lineup-score-predictor/
├── app/                        # FastAPI backend
│   ├── main.py                 # App entrypoint, lifespan, CORS
│   ├── config.py               # Settings via pydantic-settings
│   ├── database.py             # Async SQLAlchemy engine + session
│   ├── models/                 # ORM models (User, Team, TeamPlayer)
│   ├── schemas/                # Pydantic request/response schemas
│   ├── routers/                # API route handlers
│   └── services/               # Business logic layer
├── frontend/                   # Streamlit app
│   ├── app.py                  # Entry point + navigation
│   ├── api_client.py           # Backend HTTP client
│   └── pages/                  # UI pages (register, login, lineup, teams, leaderboard)
├── alembic/                    # Database migrations
├── tests/                      # pytest test suite
├── docker-compose.yml          # Postgres container
├── requirements.txt            # Python dependencies
├── start.sh                    # One-command setup & run
└── CLAUDE.md                   # AI agent context guide
```

## Positions Supported

Goalkeeper: `GK` | Defenders: `CB`, `LB`, `RB`, `LWB`, `RWB`, `FB`, `SW` | Midfielders: `CM`, `CDM`, `CAM`, `LCM`, `RCM`, `LM`, `RM`, `DM`, `AM` | Forwards: `ST`, `CF`, `LW`, `RW`, `LF`, `RF`, `SS`

## License

MIT
