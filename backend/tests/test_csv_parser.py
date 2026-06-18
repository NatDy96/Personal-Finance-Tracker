import io

from categorisation.categories import UNCATEGORISED
from parsing.csv_parser import ParseFailure, _to_cents, parse_csv


def _csv_bytes(text: str) -> io.BytesIO:
    return io.BytesIO(text.encode("utf-8"))


def test_parses_cba_style_csv_into_cents_and_uncategorised():
    csv_text = "Date,Amount,Description,Balance\n01/01/2026,-45.00,Woolworths,1000.00\n"
    result = parse_csv(_csv_bytes(csv_text))
    assert not isinstance(result, ParseFailure)
    assert len(result) == 1
    txn = result[0]
    assert txn["amount_cents"] == -4500
    assert txn["description"] == "Woolworths"
    assert txn["category"] == UNCATEGORISED
    assert txn["is_corrected"] == 0


def test_returns_parse_failure_when_columns_cannot_be_detected():
    csv_text = "foo,bar\n1,2\n"
    result = parse_csv(_csv_bytes(csv_text))
    assert isinstance(result, ParseFailure)
    assert result.error == "column_detection_failed"


def test_empty_csv_returns_empty_list():
    csv_text = "Date,Amount,Description\n"
    result = parse_csv(_csv_bytes(csv_text))
    assert result == []


def test_to_cents_handles_negative_decimal_and_currency_symbol():
    assert _to_cents("-45.00") == -4500
    assert _to_cents("$45.00") == 4500
    assert _to_cents("(45.00)") == -4500
    assert _to_cents("1,234.56") == 123456
    assert _to_cents("10") == 1000


def test_to_cents_handles_single_digit_fraction():
    assert _to_cents("10.5") == 1050


def test_skips_rows_with_unparseable_date_or_amount_instead_of_crashing():
    csv_text = (
        "Date,Amount,Description,Balance\n"
        "01/01/2026,-45.00,Woolworths,1000.00\n"
        "Pending,N/A,Coles,1000.00\n"
        "02/01/2026,-12.00,Netflix,988.00\n"
    )
    result = parse_csv(_csv_bytes(csv_text))
    assert not isinstance(result, ParseFailure)
    assert [txn["description"] for txn in result] == ["Woolworths", "Netflix"]
