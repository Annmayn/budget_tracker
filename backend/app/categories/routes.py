from typing import Annotated

from fastapi import APIRouter, Path

from app.categories import service
from app.categories.schemas import (
    CategoryCreate,
    CategoryOrder,
    CategoryRead,
    CategoryUpdate,
)
from app.db import SessionDep
from app.spaces.dependencies import CurrentSpace

# Ids are Postgres integers. A number outside their range would make the query fail.
CategoryId = Annotated[int, Path(ge=1, le=2**31 - 1)]

router = APIRouter(prefix="/spaces/{space_id}/categories")


@router.get("")
def get_categories(space: CurrentSpace, session: SessionDep) -> list[CategoryRead]:
    return [
        CategoryRead.model_validate(category, from_attributes=True)
        for category in service.list_categories(session, space.id)
    ]


@router.post("", status_code=201)
def create_category(
    data: CategoryCreate, space: CurrentSpace, session: SessionDep
) -> CategoryRead:
    category = service.create_category(session, space.id, data)
    session.commit()
    return CategoryRead.model_validate(category, from_attributes=True)


# Before the route with an id, which would otherwise take "order" for one.
@router.put("/order")
def reorder_categories(
    data: CategoryOrder, space: CurrentSpace, session: SessionDep
) -> list[CategoryRead]:
    categories = service.reorder_categories(session, space.id, data)
    session.commit()
    return [
        CategoryRead.model_validate(category, from_attributes=True)
        for category in categories
    ]


@router.put("/{category_id}")
def update_category(
    category_id: CategoryId,
    data: CategoryUpdate,
    space: CurrentSpace,
    session: SessionDep,
) -> CategoryRead:
    category = service.update_category(session, space.id, category_id, data)
    session.commit()
    return CategoryRead.model_validate(category, from_attributes=True)
