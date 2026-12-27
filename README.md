# Budget Tracker

A mobile-first expense tracker. `frontend/` is React + TypeScript + Vite, `backend/` is FastAPI + Postgres.

## Prerequisites

- Docker with Compose
- [uv](https://docs.astral.sh/uv/)
- Node with `npm`

## Setup

### Database

From the repo root, create your `.env` and start Postgres:

```sh
cp .env.example .env
docker compose up -d --wait
```

The database settings in `.env` are applied only when the volume is first created.

### Backend

```sh
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

The API docs are at <http://127.0.0.1:8000/docs>.
