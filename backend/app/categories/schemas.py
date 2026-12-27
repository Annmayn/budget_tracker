from pydantic import BaseModel

from app.categories.constants import CategoryType, ColorName, IconName
from app.spaces.schemas import Name


class CategoryCreate(BaseModel):
    name: Name
    icon: IconName
    color: ColorName
    type: CategoryType


class CategoryRead(BaseModel):
    id: int
    name: str
    icon: IconName
    color: ColorName
    type: CategoryType


class CategoryUpdate(BaseModel):
    """Has no type: changing it would flip the category's past transactions."""

    name: Name
    icon: IconName
    color: ColorName


class CategoryOrder(BaseModel):
    type: CategoryType
    # Every category of the type, in the new order.
    category_ids: list[int]
