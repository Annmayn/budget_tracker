from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import OperationalError
from sqlmodel import select

from app.db import SessionDep
from app.health.schemas import HealthRead

router = APIRouter()


@router.get("/health")
def get_health(session: SessionDep) -> HealthRead:
    try:
        session.exec(select(1))
    except OperationalError as error:
        # The original error can contain connection details, so keep it out of the response.
        raise HTTPException(status_code=503, detail="Database unavailable") from error
    return HealthRead(status="ok", database="ok")
