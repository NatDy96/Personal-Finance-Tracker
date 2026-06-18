"""SQLite schema and connection helpers for PocketLedger.

Amounts are stored as integer cents (amount_cents) to avoid floating-point
rounding errors. Convert to dollars only at display time.
"""

import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).parent / "data" / "pocketledger.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    description TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    category TEXT NOT NULL,
    is_corrected INTEGER NOT NULL DEFAULT 0,
    needs_review INTEGER NOT NULL DEFAULT 0
);
"""


def get_connection(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Open a SQLite connection with row access by column name."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DEFAULT_DB_PATH) -> None:
    """Create the transactions table if it doesn't already exist."""
    conn = get_connection(db_path)
    try:
        conn.execute(SCHEMA)
        conn.commit()
    finally:
        conn.close()


def insert_transactions(transactions: list[dict], db_path: Path = DEFAULT_DB_PATH) -> list[dict]:
    """Insert parsed transactions and return them with assigned ids."""
    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()
        inserted = []
        for txn in transactions:
            cursor.execute(
                """
                INSERT INTO transactions (date, description, amount_cents, category, is_corrected, needs_review)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    txn["date"],
                    txn["description"],
                    txn["amount_cents"],
                    txn["category"],
                    txn.get("is_corrected", 0),
                    txn.get("needs_review", 0),
                ),
            )
            inserted.append({**txn, "id": cursor.lastrowid})
        conn.commit()
        return inserted
    finally:
        conn.close()


def get_all_transactions(db_path: Path = DEFAULT_DB_PATH) -> list[dict]:
    """Fetch all stored transactions, most recent first."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute("SELECT * FROM transactions ORDER BY date DESC, id DESC").fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
