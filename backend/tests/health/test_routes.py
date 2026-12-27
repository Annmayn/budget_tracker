from collections.abc import Iterator

from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine

from app.db import get_session
from app.main import app


def test_health_is_ok_when_the_database_answers(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_is_503_when_the_database_is_unreachable(client: TestClient) -> None:
    def unreachable_session() -> Iterator[Session]:
        # Nothing listens on port 1, so the connection is refused at once.
        with Session(create_engine("postgresql+psycopg://localhost:1/none")) as session:
            yield session

    app.dependency_overrides[get_session] = unreachable_session

    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
