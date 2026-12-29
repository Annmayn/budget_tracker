# Budget Tracker

A mobile-first expense tracker. `frontend/` is React + TypeScript + Vite, `backend/` is FastAPI + Postgres.

## Prerequisites

- Docker with Compose
- [uv](https://docs.astral.sh/uv/)
- Node with `npm`

## Setup

From the repo root, create your `.env`:

```sh
cp .env.example .env
```

The database settings in `.env` are applied only when the volume is first created.

### Everything in Docker

```sh
docker compose up
```

This starts Postgres, runs the migrations, then starts the backend and the frontend. If a migration fails, the backend does not start. Open <http://localhost:5173>. Code changes reload on their own. After a new migration or dependency, run it again.

To run the backend and frontend outside Docker instead, follow the steps below.

### Database

```sh
docker compose up -d --wait db
```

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

## Deployment

Every push to `main` that passes CI is deployed by the `deploy` job in `.github/workflows/ci.yml`. It builds the images, pushes them to GitHub's registry, runs the migrations on the server, then starts the new version. If a migration fails, the previous version keeps running. The job is skipped until `DEPLOY_HOST` is set.

### Server setup, once

You need an x86-64 Linux server with Docker and Compose, ports 80 and 443 open, and a domain that points to it.

1. Create a deploy user that can run `docker`. This makes it as powerful as root, so use it only for deploying.
2. As that user, create `~/budget-tracker/.env`. Generate the password with `openssl rand -hex 24`: it goes into a URL, so it can't contain special characters.

   ```sh
   DOMAIN=budget.example.com
   POSTGRES_USER=budget
   POSTGRES_PASSWORD=change-me
   POSTGRES_DB=budget_tracker
   ```

3. Create an SSH key only for deploying, with `ssh-keygen -t ed25519 -N "" -f deploy_key`, outside the repo. Add `deploy_key.pub` to the deploy user's `~/.ssh/authorized_keys`.
4. In the GitHub repo, under Settings > Secrets and variables > Actions, add:

   | Kind | Name | Value |
   |---|---|---|
   | Secret | `DEPLOY_SSH_KEY` | the contents of `deploy_key` |
   | Secret | `DEPLOY_KNOWN_HOSTS` | the output of `ssh-keyscan <server>`, after checking it is your server's key |
   | Variable | `DEPLOY_USER` | the deploy user's name |
   | Variable | `DEPLOY_HOST` | the server's address, the same one used with `ssh-keyscan` |

To undo a release, revert its commit on `main`. The database is not backed up automatically.
