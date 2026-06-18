"""Per-bank CSV header heuristics.

Each bank format is isolated as its own set of header aliases so that one
bank's export quirks never affect detection for another. To add a new bank,
add a new BankFormat here rather than editing the generic detection logic.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class BankFormat:
    name: str
    date_aliases: tuple[str, ...]
    amount_aliases: tuple[str, ...]
    description_aliases: tuple[str, ...]


CBA = BankFormat(
    name="cba",
    date_aliases=("date",),
    amount_aliases=("amount",),
    description_aliases=("description",),
)

ANZ = BankFormat(
    name="anz",
    date_aliases=("date", "transaction date"),
    amount_aliases=("amount",),
    description_aliases=("description", "details"),
)

NAB = BankFormat(
    name="nab",
    date_aliases=("date",),
    amount_aliases=("amount",),
    description_aliases=("description", "narrative"),
)

KNOWN_FORMATS: tuple[BankFormat, ...] = (CBA, ANZ, NAB)
