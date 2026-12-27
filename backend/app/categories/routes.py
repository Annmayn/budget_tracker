from fastapi import APIRouter

from app.categories import service
from app.categories.schemas import CategoryCreate, CategoryRead
from app.db import SessionDep
from app.spaces.dependencies import CurrentSpace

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
