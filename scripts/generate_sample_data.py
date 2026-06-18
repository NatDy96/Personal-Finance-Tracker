"""Generate synthetic bank statement CSVs for testing and demos.

Never use real bank data anywhere in this project — this script produces
fake-but-realistic transaction data in CBA/ANZ/NAB export formats so the
parser and dashboard can be exercised safely.
"""

import argparse
import csv
import random
from datetime import date, timedelta

MERCHANTS_BY_CATEGORY = {
    "Groceries": [("Woolworths", (15, 180)), ("Coles", (10, 160)), ("Aldi", (8, 120))],
    "Rent": [("Property Co Rent", (1800, 2600))],
    "Utilities": [("Origin Energy", (60, 220)), ("Telstra", (40, 110)), ("Sydney Water", (30, 150))],
    "Entertainment": [("Netflix", (10, 23)), ("Spotify", (10, 18)), ("Event Cinemas", (15, 60))],
    "Transport": [("Uber", (8, 45)), ("Opal Top Up", (10, 60)), ("Shell", (40, 100))],
    "Dining": [("McDonald's", (8, 25)), ("Guzman y Gomez", (12, 30)), ("Local Cafe", (5, 20))],
    "Shopping": [("JB Hi-Fi", (20, 400)), ("Kmart", (10, 150)), ("Amazon AU", (10, 300))],
    "Income": [("Salary Deposit", (1500, 4500))],
}

BANK_FIELDNAMES = {
    "cba": ["Date", "Amount", "Description", "Balance"],
    "anz": ["Transaction Date", "Amount", "Details"],
    "nab": ["Date", "Amount", "Narrative"],
}

BANK_DATE_FORMAT = {
    "cba": "%d/%m/%Y",
    "anz": "%d/%m/%Y",
    "nab": "%d %b %Y",
}


def _random_transaction(day: date) -> tuple[str, int]:
    category = random.choice(list(MERCHANTS_BY_CATEGORY.keys()))
    merchant, (low, high) = random.choice(MERCHANTS_BY_CATEGORY[category])
    amount = round(random.uniform(low, high), 2)
    if category != "Income":
        amount = -amount
    return merchant, amount


def generate_rows(rows: int) -> list[tuple[date, str, float]]:
    today = date.today()
    start = today - timedelta(days=90)
    transactions = []
    for _ in range(rows):
        day = start + timedelta(days=random.randint(0, 90))
        merchant, amount = _random_transaction(day)
        transactions.append((day, merchant, amount))
    transactions.sort(key=lambda t: t[0])
    return transactions


def write_csv(bank: str, rows: int, output_path: str) -> None:
    fieldnames = BANK_FIELDNAMES[bank]
    date_format = BANK_DATE_FORMAT[bank]
    description_field = fieldnames[2]
    balance = 5000.0

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for day, merchant, amount in generate_rows(rows):
            balance = round(balance + amount, 2)
            row = {
                fieldnames[0]: day.strftime(date_format),
                "Amount": f"{amount:.2f}",
                description_field: merchant,
            }
            if "Balance" in fieldnames:
                row["Balance"] = f"{balance:.2f}"
            writer.writerow(row)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=250, help="number of synthetic transactions")
    parser.add_argument("--bank", choices=sorted(BANK_FIELDNAMES), default="cba")
    parser.add_argument("--output", default=None, help="output CSV path (default: sample_<bank>.csv)")
    args = parser.parse_args()

    output_path = args.output or f"sample_{args.bank}.csv"
    write_csv(args.bank, args.rows, output_path)
    print(f"Wrote {args.rows} synthetic transactions to {output_path}")


if __name__ == "__main__":
    main()
