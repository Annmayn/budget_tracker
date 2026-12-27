from typing import Literal

# The names of the drawings in frontend/src/images/category-icons.svg. They are stored in
# the database, so never rename or remove one.
IconName = Literal[
    # Food
    "utensils",
    "coffee",
    "pizza",
    "apple",
    "beer",
    "cake",
    "shopping-cart",
    # Transport
    "bus",
    "car",
    "fuel",
    "train-front",
    "bike",
    "plane",
    # Home
    "house",
    "bed-double",
    "sofa",
    "plug",
    "droplet",
    "wifi",
    "wrench",
    # Health
    "heart-pulse",
    "pill",
    "stethoscope",
    "dumbbell",
    "scissors",
    # Fun
    "party-popper",
    "film",
    "music",
    "gamepad-2",
    "ticket",
    "camera",
    "palette",
    "book-open",
    "tent",
    # Shopping
    "shopping-bag",
    "shirt",
    "gem",
    "gift",
    "smartphone",
    "tv",
    # People
    "users",
    "baby",
    "paw-print",
    "heart-handshake",
    "flower-2",
    # Work and study
    "briefcase",
    "graduation-cap",
    "laptop",
    # Money
    "banknote",
    "wallet",
    "piggy-bank",
    "credit-card",
    "landmark",
    "chart-line",
    "receipt",
    "hand-coins",
    "shield",
    # Other
    "umbrella",
    "package",
    "star",
]

# Stored in the database too. The frontend has the shade of each. There is no red or
# green: they only mean expense and income.
ColorName = Literal[
    "orange",
    "amber",
    "teal",
    "blue",
    "indigo",
    "purple",
    "pink",
    "brown",
    "slate",
    "ink",
]

CategoryType = Literal["expense", "income"]

# Every new space starts with these, in this order.
DEFAULT_CATEGORIES: dict[CategoryType, list[tuple[str, IconName, ColorName]]] = {
    "expense": [
        ("Food", "utensils", "orange"),
        ("Eating out", "pizza", "ink"),
        ("Transport", "bus", "blue"),
        ("Taxi", "car", "slate"),
        ("Home", "house", "indigo"),
        ("Fun", "party-popper", "pink"),
        ("Health", "heart-pulse", "teal"),
        ("Shopping", "shopping-bag", "amber"),
        ("Education", "graduation-cap", "purple"),
        ("Gifts", "gift", "brown"),
    ],
    "income": [
        ("Salary", "banknote", "teal"),
        ("Freelance", "laptop", "blue"),
        ("Interest", "piggy-bank", "amber"),
        ("Stock", "chart-line", "purple"),
        ("Gifts", "gift", "brown"),
        ("Other", "wallet", "slate"),
    ],
}
