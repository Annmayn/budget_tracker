from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import URL, Engine, make_url, text
from sqlmodel import Session, create_engine

from app.config import settings
from app.db import get_session
from app.main import app


def recreate_test_database() -> URL:
    url = make_url(settings.database_url)
    # Always a different name, so the tests can never touch the development data.
    test_url = url.set(database=f"{url.database}_test")

    # CREATE and DROP DATABASE cannot run inside a transaction.
    engine = create_engine(url, isolation_level="AUTOCOMMIT")
    name = engine.dialect.identifier_preparer.quote(test_url.database)
    with engine.connect() as connection:
        # FORCE closes connections left open by a database tool, which block the drop.
        connection.execute(text(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)"))
        connection.execute(text(f"CREATE DATABASE {name}"))
    engine.dispose()
    return test_url


@pytest.fixture(scope="session")
def alembic_config() -> Config:
    config = Config(Path(__file__).parents[1] / "alembic.ini")
    config.attributes["database_url"] = recreate_test_database()
    return config


@pytest.fixture(scope="session")
def engine(alembic_config: Config) -> Iterator[Engine]:
    command.upgrade(alembic_config, "head")
    engine = create_engine(alembic_config.attributes["database_url"])
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """A session whose changes, even committed ones, are undone after the test."""
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(
            connection, join_transaction_mode="create_savepoint"
        ) as test_session:
            yield test_session
        transaction.rollback()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    # As in the app, each request gets a session of its own, so a test cannot see
    # changes that a route forgot to commit.
    def request_session() -> Iterator[Session]:
        with Session(
            session.connection(), join_transaction_mode="create_savepoint"
        ) as own_session:
            yield own_session

    app.dependency_overrides[get_session] = request_session
    # The client sends the Secure session cookie only over HTTPS.
    with TestClient(app, base_url="https://testserver") as test_client:
        yield test_client
    app.dependency_overrides.clear()
