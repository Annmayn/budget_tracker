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
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Run `uv run alembic upgrade head` again whenever new migrations arrive. The API docs are at <http://127.0.0.1:8000/docs>.

To run the backend checks, with the database running:

```sh
uv run ruff format . && uv run ruff check .
uv run pytest
```

The tests use their own database, `<POSTGRES_DB>_test`, which they recreate on every run.

### Frontend

With the database and backend running, in another terminal from the repo root:

```sh
cd frontend
npm install
npm run dev
```

Open the URL it prints. The page should show the log in screen. Create an account to check that the database works too. If you see an error, check that the backend and Postgres are running, and that the migrations have run.
