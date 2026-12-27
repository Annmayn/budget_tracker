from collections.abc import Sequence

from sqlmodel import Session, func, select

from app.categories.constants import DEFAULT_CATEGORIES
from app.categories.models import Category
from app.categories.schemas import CategoryCreate


def add_default_categories(session: Session, space_id: int) -> None:
    for category_type, defaults in DEFAULT_CATEGORIES.items():
        for position, (name, icon, color) in enumerate(defaults):
            session.add(
                Category(
                    space_id=space_id,
                    name=name,
                    icon=icon,
                    color=color,
                    type=category_type,
                    position=position,
                )
            )
    session.flush()


def list_categories(session: Session, space_id: int) -> Sequence[Category]:
    """Expenses first, each type in the order the users chose."""
    return session.exec(
        select(Category)
        .where(Category.space_id == space_id)
        # Two categories added at the same moment can get the same position.
        .order_by(Category.type, Category.position, Category.id)
    ).all()


def create_category(session: Session, space_id: int, data: CategoryCreate) -> Category:
    """Adds it after the others of its type."""
    last_position = session.exec(
        select(func.max(Category.position)).where(
            Category.space_id == space_id, Category.type == data.type
        )
    ).one()
    category = Category(
        space_id=space_id,
        name=data.name,
        icon=data.icon,
        color=data.color,
        type=data.type,
        position=0 if last_position is None else last_position + 1,
    )
    session.add(category)
    session.flush()
    return category
