from pathlib import Path
from typing import get_args
from xml.etree import ElementTree

from app.categories.constants import IconName

FRONTEND = Path(__file__).parents[3] / "frontend" / "src"


def test_every_icon_name_has_a_drawing_and_every_drawing_a_name() -> None:
    sprite = ElementTree.parse(FRONTEND / "images" / "category-icons.svg")
    ids = [
        symbol.get("id") for symbol in sprite.iter("{http://www.w3.org/2000/svg}symbol")
    ]

    assert sorted(ids) == sorted(get_args(IconName))
