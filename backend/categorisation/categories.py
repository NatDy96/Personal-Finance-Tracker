"""Single source of truth for the fixed transaction category enum.

Every other module (parsing, routes, future Ollama categorisation) must
import CATEGORIES/UNCATEGORISED from here rather than hardcoding the list.
"""

CATEGORIES: list[str] = [
    "Groceries",
    "Rent",
    "Utilities",
    "Entertainment",
    "Transport",
    "Dining",
    "Shopping",
    "Income",
    "Other",
]

UNCATEGORISED: str = "Uncategorised"
