import pandas as pd

from parsing.column_detector import detect_columns


def test_detects_cba_format():
    df = pd.DataFrame(
        {
            "Date": ["01/01/2026"],
            "Amount": ["-45.00"],
            "Description": ["Woolworths"],
            "Balance": ["1000.00"],
        }
    )
    mapping = detect_columns(df)
    assert mapping is not None
    assert mapping.matched_format == "cba"
    assert mapping.date_col == "Date"
    assert mapping.amount_col == "Amount"
    assert mapping.description_col == "Description"


def test_detects_anz_format_with_details_column():
    df = pd.DataFrame(
        {
            "Transaction Date": ["01/01/2026"],
            "Amount": ["-12.50"],
            "Details": ["Coles"],
        }
    )
    mapping = detect_columns(df)
    assert mapping is not None
    assert mapping.matched_format == "anz"
    assert mapping.description_col == "Details"


def test_detects_nab_format_with_narrative_column():
    df = pd.DataFrame(
        {
            "Date": ["01/01/2026"],
            "Amount": ["-30.00"],
            "Narrative": ["Uber"],
        }
    )
    mapping = detect_columns(df)
    assert mapping is not None
    assert mapping.matched_format == "nab"
    assert mapping.description_col == "Narrative"


def test_generic_fallback_for_unknown_headers():
    df = pd.DataFrame(
        {
            "txn_date": ["2026-01-01", "2026-01-02"],
            "value": ["-10.00", "-20.00"],
            "merchant": ["JB Hi-Fi", "Netflix"],
        }
    )
    mapping = detect_columns(df)
    assert mapping is not None
    assert mapping.matched_format == "generic"
    assert mapping.date_col == "txn_date"
    assert mapping.amount_col == "value"
    assert mapping.description_col == "merchant"


def test_returns_none_when_no_date_column_present():
    df = pd.DataFrame({"value": ["-10.00"], "merchant": ["JB Hi-Fi"]})
    assert detect_columns(df) is None
