from typing import Annotated

from fastapi import APIRouter, HTTPException, Path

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
    try:
        categories = service.reorder_categories(session, space.id, data)
    except service.CategoriesChangedError as error:
        raise HTTPException(
            409, "The categories have changed. Reload and try again."
        ) from error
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
    try:
        category = service.update_category(session, space.id, category_id, data)
    except service.CategoryNotFoundError as error:
        raise HTTPException(404, "Category not found") from error
    session.commit()
    return CategoryRead.model_validate(category, from_attributes=True)
