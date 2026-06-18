"""CSV parsing: read a bank statement export into normalised transaction
dicts ready for SQLite insertion.
"""

import re
from dataclasses import dataclass
from typing import IO, Union

import pandas as pd

from categorisation.categories import UNCATEGORISED

from .column_detector import detect_columns


@dataclass(frozen=True)
class ParseFailure:
    error: str = "column_detection_failed"


def _to_cents(raw_amount: object) -> int:
    """Convert a raw amount value (possibly a string with $ or commas) to
    integer cents. Never use float arithmetic for the final stored value.
    """
    text = str(raw_amount).strip().replace("$", "").replace(",", "")
    negative = text.startswith("(") and text.endswith(")")
    if negative:
        text = text[1:-1]
    if text.startswith("-"):
        negative = True
        text = text[1:]

    if "." in text:
        whole, _, fraction = text.partition(".")
        fraction = (fraction + "00")[:2]
    else:
        whole, fraction = text, "00"

    whole = whole or "0"
    cents = int(whole) * 100 + int(fraction)
    return -cents if negative else cents


def _normalise_description(raw: object) -> str:
    return re.sub(r"\s+", " ", str(raw)).strip()


def parse_csv(file: Union[str, IO[bytes]]) -> Union[list[dict], ParseFailure]:
    """Parse a CSV file-like object/path into a list of normalised
    transaction dicts, or a ParseFailure if columns can't be detected.
    """
    df = pd.read_csv(file, dtype=str)
    if df.empty:
        return []

    mapping = detect_columns(df)
    if mapping is None:
        return ParseFailure()

    transactions = []
    for _, row in df.iterrows():
        try:
            date = pd.to_datetime(row[mapping.date_col], format="mixed").date().isoformat()
            amount_cents = _to_cents(row[mapping.amount_col])
        except (ValueError, TypeError):
            # Row has an unparseable date/amount (blank line, "Pending" placeholder,
            # etc). Skip it rather than failing the whole upload.
            continue
        transactions.append(
            {
                "date": date,
                "description": _normalise_description(row[mapping.description_col]),
                "amount_cents": amount_cents,
                "category": UNCATEGORISED,
                "is_corrected": 0,
                "needs_review": 0,
            }
        )
    return transactions
