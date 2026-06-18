"""Batch categorisation of parsed transactions via local Ollama.

Never raises: any failure (Ollama unreachable, malformed JSON, an
out-of-enum category) degrades the affected transactions to "Other" with
needs_review=1 rather than interrupting the upload. This is the load-bearing
guarantee from CLAUDE.md — one bad batch must never block the rest.
"""

import json
import logging

from . import ollama_client
from .categories import CATEGORIES
from .prompts import build_batch_prompt

logger = logging.getLogger(__name__)

BATCH_SIZE = 15
FALLBACK_CATEGORY = "Other"


def _fallback_batch(batch: list[dict]) -> list[dict]:
    return [{**txn, "category": FALLBACK_CATEGORY, "needs_review": 1} for txn in batch]


def _categorise_batch(batch: list[dict]) -> list[dict]:
    try:
        raw_response = ollama_client.call_ollama(build_batch_prompt(batch))
        mapping = json.loads(raw_response)
        if not isinstance(mapping, dict):
            raise ValueError("Ollama response was not a JSON object")
    except Exception:
        logger.warning("Categorisation batch failed, falling back to 'Other'", exc_info=True)
        return _fallback_batch(batch)

    categorised = []
    for i, txn in enumerate(batch):
        category = mapping.get(str(i))
        if category in CATEGORIES:
            categorised.append({**txn, "category": category, "needs_review": 0})
        else:
            categorised.append({**txn, "category": FALLBACK_CATEGORY, "needs_review": 1})
    return categorised


def categorise_transactions(transactions: list[dict]) -> list[dict]:
    """Categorise all transactions in batches of BATCH_SIZE, preserving order."""
    results = []
    for start in range(0, len(transactions), BATCH_SIZE):
        batch = transactions[start : start + BATCH_SIZE]
        results.extend(_categorise_batch(batch))
    return results
