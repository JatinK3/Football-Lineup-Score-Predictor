#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

# ── Colors ──
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log()  { echo -e "${GREEN}[start]${NC} $1"; }
warn() { echo -e "${YELLOW}[start]${NC} $1"; }
err()  { echo -e "${RED}[start]${NC} $1"; }

# ── 1. Check prerequisites ──
for cmd in docker python3 pip; do
    if ! command -v "$cmd" &>/dev/null; then
        err "$cmd is not installed. Please install it and retry."
        exit 1
    fi
done

# ── 2. Environment file ──
if [ ! -f .env ]; then
    log "Creating .env from .env.example ..."
    cp .env.example .env
    warn "Please set your GROQ_API_KEY in .env before using the scoring endpoint."
fi

# ── 3. Python virtual environment ──
if [ ! -d .venv ]; then
    log "Creating virtual environment ..."
    python3 -m venv .venv
fi

log "Activating virtual environment ..."
source .venv/bin/activate

log "Installing dependencies ..."
pip install -q -r requirements.txt

# ── 4. Start Postgres ──
if ! docker compose ps --status running 2>/dev/null | grep -q "db"; then
    log "Starting Postgres container ..."
    docker compose up -d db
    log "Waiting for Postgres to be ready ..."
    until docker compose exec db pg_isready -U user &>/dev/null; do
        sleep 1
    done
    log "Postgres is ready."
else
    log "Postgres is already running."
fi

# ── 5. Run database migrations ──
log "Running Alembic migrations ..."
if [ -z "$(ls -A alembic/versions/*.py 2>/dev/null)" ]; then
    alembic revision --autogenerate -m "initial tables"
fi
alembic upgrade head

# ── 6. Start services ──
case "${1:-all}" in
    backend)
        log "Starting FastAPI server on http://localhost:9001 ..."
        uvicorn app.main:app --reload --host 0.0.0.0 --port 9001
        ;;
    frontend)
        log "Starting Streamlit on http://localhost:8501 ..."
        streamlit run frontend/app.py --server.port 8501
        ;;
    all)
        log "Starting FastAPI server on http://localhost:9001 ..."
        uvicorn app.main:app --reload --host 0.0.0.0 --port 9001 &
        BACKEND_PID=$!
        log "Starting Streamlit on http://localhost:8501 ..."
        streamlit run frontend/app.py --server.port 8501 &
        FRONTEND_PID=$!
        trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT
        wait
        ;;
    *)
        err "Usage: ./start.sh [backend|frontend|all]"
        exit 1
        ;;
esac
