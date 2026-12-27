from collections.abc import Iterator
from datetime import UTC, datetime
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine

from app.config import settings

# Pre-ping replaces stale connections, so the app recovers after a database restart.
engine = create_engine(settings.database_url, pool_pre_ping=True)


def utc_now() -> datetime:
    return datetime.now(UTC)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
