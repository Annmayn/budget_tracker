from typing import Annotated

from fastapi import Depends, HTTPException, Path

from app.auth.dependencies import CurrentUser
from app.db import SessionDep
from app.spaces.models import Space
from app.spaces.service import find_member_space

# Ids are Postgres integers. A larger number would make the query fail.
SpaceId = Annotated[int, Path(le=2**31 - 1)]


def current_space(space_id: SpaceId, user: CurrentUser, session: SessionDep) -> Space:
    space = find_member_space(session, space_id, user.id)
    if space is None:
        # The same answer for both cases, so it does not reveal which spaces exist.
        raise HTTPException(404, "Space not found")
    return space


CurrentSpace = Annotated[Space, Depends(current_space)]
