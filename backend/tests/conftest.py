from collections.abc import Iterator

import pytest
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
def engine() -> Iterator[Engine]:
    engine = create_engine(recreate_test_database())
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
    app.dependency_overrides[get_session] = lambda: session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
