import pytest
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.auth.models import User
from app.categories.models import Category
from app.spaces.service import create_space


def add_category(session: Session, space_id: int, category_type: str) -> None:
    session.add(
        Category(
            space_id=space_id,
            name="Food",
            icon="utensils",
            color="orange",
            type=category_type,
            position=0,
        )
    )
    session.flush()


def test_category_type_must_be_expense_or_income(session: Session) -> None:
    user = User(name="Asha", email="asha@example.com", password_hash="hash")
    session.add(user)
    session.flush()
    space = create_space(session, user.id, "Home", "NPR")

    with pytest.raises(IntegrityError, match="categories_type_check"):
        add_category(session, space.id, "transfer")


def test_category_must_belong_to_an_existing_space(session: Session) -> None:
    with pytest.raises(IntegrityError, match="categories_space_id_fkey"):
        add_category(session, 0, "expense")
