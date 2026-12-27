from fastapi import APIRouter

from app.auth.dependencies import CurrentUser
from app.db import SessionDep
from app.spaces.dependencies import CurrentSpace
from app.spaces.schemas import SpaceCreate, SpaceRead, SpaceUpdate
from app.spaces.service import create_space, list_spaces, set_archived

router = APIRouter()


@router.get("/spaces")
def get_spaces(user: CurrentUser, session: SessionDep) -> list[SpaceRead]:
    return [
        SpaceRead.model_validate(space, from_attributes=True)
        for space in list_spaces(session, user.id)
    ]


@router.post("/spaces", status_code=201)
def post_space(data: SpaceCreate, user: CurrentUser, session: SessionDep) -> SpaceRead:
    space = create_space(session, user.id, data.name, data.main_currency)
    session.commit()
    return SpaceRead.model_validate(space, from_attributes=True)


@router.patch("/spaces/{space_id}")
def patch_space(
    data: SpaceUpdate, space: CurrentSpace, session: SessionDep
) -> SpaceRead:
    set_archived(session, space, data.archived)
    session.commit()
    return SpaceRead.model_validate(space, from_attributes=True)
