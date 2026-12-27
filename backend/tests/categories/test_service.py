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
        assert [(item.type, item.position, item.name) for item in categories] == [
            ("expense", 0, "Food"),
            ("expense", 1, "Transport"),
            ("expense", 2, "Home"),
            ("expense", 3, "Fun"),
            ("expense", 4, "Health"),
            ("expense", 5, "Shopping"),
            ("expense", 6, "Education"),
            ("expense", 7, "Gifts"),
            ("income", 0, "Salary"),
            ("income", 1, "Freelance"),
            ("income", 2, "Gifts"),
            ("income", 3, "Other"),
        ]


def test_default_categories_use_known_icons_and_colors() -> None:
    # Nothing else checks them: they do not go through the API.
    for defaults in DEFAULT_CATEGORIES.values():
        for _, icon, color in defaults:
            assert icon in get_args(IconName)
            assert color in get_args(ColorName)
