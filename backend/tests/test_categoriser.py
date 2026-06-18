import json
from unittest.mock import patch

from categorisation.categoriser import BATCH_SIZE, categorise_transactions


def _txn(description: str, amount_cents: int = -1000) -> dict:
    return {
        "date": "2026-01-01",
        "description": description,
        "amount_cents": amount_cents,
        "category": "Uncategorised",
        "is_corrected": 0,
        "needs_review": 0,
    }


def test_assigns_valid_categories_from_ollama_response():
    transactions = [_txn("Woolworths"), _txn("Netflix")]
    response = json.dumps({"0": "Groceries", "1": "Entertainment"})

    with patch("categorisation.categoriser.ollama_client.call_ollama", return_value=response):
        result = categorise_transactions(transactions)

    assert result[0]["category"] == "Groceries"
    assert result[0]["needs_review"] == 0
    assert result[1]["category"] == "Entertainment"
    assert result[1]["needs_review"] == 0


def test_out_of_enum_category_falls_back_to_other_and_flags_review():
    transactions = [_txn("Mystery Charge")]
    response = json.dumps({"0": "NotARealCategory"})

    with patch("categorisation.categoriser.ollama_client.call_ollama", return_value=response):
        result = categorise_transactions(transactions)

    assert result[0]["category"] == "Other"
    assert result[0]["needs_review"] == 1


def test_malformed_json_response_falls_back_whole_batch():
    transactions = [_txn("Coles"), _txn("Uber")]

    with patch("categorisation.categoriser.ollama_client.call_ollama", return_value="not json"):
        result = categorise_transactions(transactions)

    assert all(txn["category"] == "Other" and txn["needs_review"] == 1 for txn in result)


def test_ollama_connection_failure_falls_back_without_raising():
    transactions = [_txn("Coles"), _txn("Uber")]

    with patch(
        "categorisation.categoriser.ollama_client.call_ollama",
        side_effect=ConnectionError("Ollama not running"),
    ):
        result = categorise_transactions(transactions)

    assert all(txn["category"] == "Other" and txn["needs_review"] == 1 for txn in result)


def test_batches_transactions_according_to_batch_size():
    transactions = [_txn(f"Merchant {i}") for i in range(35)]

    with patch(
        "categorisation.categoriser.ollama_client.call_ollama", return_value="not json"
    ) as mock_call:
        result = categorise_transactions(transactions)

    assert mock_call.call_count == 3  # ceil(35 / 15)
    assert len(result) == 35
    assert [txn["description"] for txn in result] == [f"Merchant {i}" for i in range(35)]
    assert BATCH_SIZE == 15
