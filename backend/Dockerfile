# Production image. Local development uses the stock uv image, see compose.yaml.
FROM ghcr.io/astral-sh/uv:python3.13-trixie-slim AS build
WORKDIR /backend
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

FROM python:3.13-slim-trixie
WORKDIR /backend
ENV PATH="/backend/.venv/bin:$PATH" PYTHONUNBUFFERED=1
COPY --from=build /backend/.venv .venv
COPY alembic.ini ./
COPY migrations migrations
COPY app app
USER nobody
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
