"""Prompt construction for batch transaction categorisation."""

from .categories import CATEGORIES

FEW_SHOT_EXAMPLES = """Examples:
0. Woolworths ($45.20 money out) -> Groceries
1. Netflix ($16.99 money out) -> Entertainment
2. Salary Deposit ($3200.00 money in) -> Income
3. Uber ($18.50 money out) -> Transport"""


def _format_amount(amount_cents: int) -> str:
    direction = "money in" if amount_cents >= 0 else "money out"
    return f"${abs(amount_cents) / 100:.2f} {direction}"


def build_batch_prompt(batch: list[dict]) -> str:
    """Build a prompt asking the model to classify each transaction in the
    batch into exactly one of the fixed categories, returned as a JSON
    object mapping each transaction's index (as a string) to its category.
    """
    category_list = ", ".join(CATEGORIES)
    lines = [
        f"{i}. {txn['description']} ({_format_amount(txn['amount_cents'])})"
        for i, txn in enumerate(batch)
    ]

    return (
        f"Categorise each bank transaction below into exactly one of: {category_list}.\n\n"
        f"{FEW_SHOT_EXAMPLES}\n\n"
        "Transactions:\n"
        f"{chr(10).join(lines)}\n\n"
        "Respond with only a JSON object mapping each transaction's number (as a string) "
        'to its category, e.g. {"0": "Groceries", "1": "Entertainment"}. '
        "Use exactly one of the listed category names for every transaction."
    )
