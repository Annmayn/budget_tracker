import re
from pathlib import Path
from typing import get_args
from xml.etree import ElementTree

from app.categories.constants import ColorName, IconName

FRONTEND = Path(__file__).parents[3] / "frontend" / "src"


def test_every_icon_name_has_a_drawing_and_every_drawing_a_name() -> None:
    sprite = ElementTree.parse(FRONTEND / "images" / "category-icons.svg")
    ids = [
        symbol.get("id") for symbol in sprite.iter("{http://www.w3.org/2000/svg}symbol")
    ]

    assert sorted(ids) == sorted(get_args(IconName))


def test_pickers_offer_every_icon_and_color_once() -> None:
    for file, names in (("icons.ts", IconName), ("colors.ts", ColorName)):
        source = (FRONTEND / "features" / "categories" / file).read_text()
        # Names are lowercase, and the titles of the icon groups are not.
        offered = re.findall(r"'([a-z][a-z0-9-]*)'", source)

        assert sorted(offered) == sorted(get_args(names))


def test_every_color_has_a_shade() -> None:
    shades = re.findall(r"--category-(\w+): #", (FRONTEND / "index.css").read_text())

    assert sorted(shades) == sorted(get_args(ColorName))
