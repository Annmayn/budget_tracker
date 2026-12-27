from fastapi import APIRouter

from app.auth.dependencies import CurrentUser
from app.db import SessionDep
from app.spaces import service
from app.spaces.dependencies import CurrentSpace
from app.spaces.schemas import SpaceCreate, SpaceRead

router = APIRouter()


@router.get("/spaces")
def get_spaces(user: CurrentUser, session: SessionDep) -> list[SpaceRead]:
    return [
        SpaceRead.model_validate(space, from_attributes=True)
        for space in service.list_spaces(session, user.id)
    ]


@router.post("/spaces", status_code=201)
def create_space(
    data: SpaceCreate, user: CurrentUser, session: SessionDep
) -> SpaceRead:
    space = service.create_space(session, user.id, data.name, data.main_currency)
    session.commit()
    return SpaceRead.model_validate(space, from_attributes=True)


@router.post("/spaces/{space_id}/archive")
def archive_space(space: CurrentSpace, session: SessionDep) -> SpaceRead:
    service.archive_space(session, space)
    session.commit()
    return SpaceRead.model_validate(space, from_attributes=True)


@router.post("/spaces/{space_id}/restore")
def restore_space(space: CurrentSpace, session: SessionDep) -> SpaceRead:
    service.restore_space(session, space)
    session.commit()
    return SpaceRead.model_validate(space, from_attributes=True)
