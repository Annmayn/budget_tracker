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
