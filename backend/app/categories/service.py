from sqlmodel import Session

from app.categories.constants import DEFAULT_CATEGORIES
from app.categories.models import Category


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
