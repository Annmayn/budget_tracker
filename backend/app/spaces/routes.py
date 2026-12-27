from fastapi import APIRouter

from app.auth.dependencies import CurrentUser
from app.db import SessionDep
from app.spaces import service
from app.spaces.dependencies import CurrentSpace
from app.spaces.schemas import SpaceCreate, SpaceRead, SpaceUpdate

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


@router.patch("/spaces/{space_id}")
def set_space_archived(
    data: SpaceUpdate, space: CurrentSpace, session: SessionDep
) -> SpaceRead:
    service.set_archived(session, space, data.archived)
    session.commit()
    return SpaceRead.model_validate(space, from_attributes=True)
