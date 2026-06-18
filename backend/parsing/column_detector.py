"""Column auto-detection: known bank header matching, with a generic
heuristic fallback for unrecognised formats.
"""

from dataclasses import dataclass

import pandas as pd

from .bank_formats import KNOWN_FORMATS

MIN_DATE_PARSE_RATIO = 0.8


@dataclass(frozen=True)
class ColumnMapping:
    date_col: str
    amount_col: str
    description_col: str
    matched_format: str  # bank format name, or "generic"


def _normalised_columns(df: pd.DataFrame) -> dict[str, str]:
    """Map normalised (lowercase, stripped) header -> original header."""
    return {str(col).strip().lower(): col for col in df.columns}


def _match_known_formats(df: pd.DataFrame) -> ColumnMapping | None:
    normalised = _normalised_columns(df)
    for fmt in KNOWN_FORMATS:
        date_col = next((normalised[a] for a in fmt.date_aliases if a in normalised), None)
        amount_col = next((normalised[a] for a in fmt.amount_aliases if a in normalised), None)
        description_col = next(
            (normalised[a] for a in fmt.description_aliases if a in normalised), None
        )
        if date_col and amount_col and description_col:
            return ColumnMapping(date_col, amount_col, description_col, fmt.name)
    return None


def _generic_fallback(df: pd.DataFrame) -> ColumnMapping | None:
    """Heuristic detection for unrecognised header names: a date-like
    column (parses with high success rate), a numeric column (amount), and
    a remaining text column (description).
    """
    date_col = None
    for col in df.columns:
        parsed = pd.to_datetime(df[col], errors="coerce", format="mixed")
        if parsed.notna().mean() >= MIN_DATE_PARSE_RATIO:
            date_col = col
            break
    if date_col is None:
        return None

    amount_col = None
    for col in df.columns:
        if col == date_col:
            continue
        numeric = pd.to_numeric(
            df[col].astype(str).str.replace(r"[$,]", "", regex=True), errors="coerce"
        )
        if numeric.notna().mean() >= MIN_DATE_PARSE_RATIO:
            amount_col = col
            break
    if amount_col is None:
        return None

    remaining = [c for c in df.columns if c not in (date_col, amount_col)]
    if not remaining:
        return None
    description_col = remaining[0]

    return ColumnMapping(date_col, amount_col, description_col, "generic")


def detect_columns(df: pd.DataFrame) -> ColumnMapping | None:
    """Detect date/amount/description columns. Tries known bank formats
    first, then falls back to generic heuristics. Returns None if no
    confident mapping could be found, signalling the caller should request
    manual column mapping from the user.
    """
    return _match_known_formats(df) or _generic_fallback(df)
