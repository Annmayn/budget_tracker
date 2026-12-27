from typing import get_args

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.categories.constants import DEFAULT_CATEGORIES, ColorName, IconName
from app.categories.models import Category
from app.spaces.models import Space


def test_new_space_starts_with_the_default_categories_in_order(
    client: TestClient, session: Session
) -> None:
    client.post(
        "/api/v1/users",
        json={
            "name": "Asha",
            "email": "asha@example.com",
            "password": "correct horse",
            "space_name": "Home",
            "main_currency": "NPR",
        },
    )
    client.post("/api/v1/spaces", json={"name": "Work", "main_currency": "USD"})

    spaces = session.exec(select(Space)).all()
    assert len(spaces) == 2
    for space in spaces:
        categories = session.exec(
            select(Category)
            .where(Category.space_id == space.id)
            .order_by(Category.type, Category.position)
        ).all()
        assert [
            (item.type, item.position, item.name, item.icon, item.color)
            for item in categories
        ] == [
            ("expense", 0, "Food", "utensils", "orange"),
            ("expense", 1, "Eating out", "pizza", "ink"),
            ("expense", 2, "Transport", "bus", "blue"),
            ("expense", 3, "Taxi", "car", "slate"),
            ("expense", 4, "Home", "house", "indigo"),
            ("expense", 5, "Fun", "party-popper", "pink"),
            ("expense", 6, "Health", "heart-pulse", "teal"),
            ("expense", 7, "Shopping", "shopping-bag", "amber"),
            ("expense", 8, "Education", "graduation-cap", "purple"),
            ("expense", 9, "Gifts", "gift", "brown"),
            ("income", 0, "Salary", "banknote", "teal"),
            ("income", 1, "Freelance", "laptop", "blue"),
            ("income", 2, "Interest", "piggy-bank", "amber"),
            ("income", 3, "Stock", "chart-line", "purple"),
            ("income", 4, "Gifts", "gift", "brown"),
            ("income", 5, "Other", "wallet", "slate"),
        ]


def test_default_categories_use_known_icons_and_colors() -> None:
    # Nothing else checks them: they do not go through the API.
    for defaults in DEFAULT_CATEGORIES.values():
        for _, icon, color in defaults:
            assert icon in get_args(IconName)
            assert color in get_args(ColorName)
