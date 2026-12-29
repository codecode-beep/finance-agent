"""Load the bank CSV into Postgres: clean merchant names and assign categories."""
import csv
from pathlib import Path

from db import get_connection

BASE = Path(__file__).parent
CSV_PATH = BASE / "data" / "sample_transactions.csv"
SCHEMA_PATH = BASE / "schema.sql"

# (text found in the bank description, clean merchant name, category)
MERCHANT_RULES = [
    ("WHOLEFDS",       "Whole Foods",        "food"),
    ("TRADER JOE",     "Trader Joe's",       "food"),
    ("CHIPOTLE",       "Chipotle",           "food"),
    ("BLUE BOTTLE",    "Blue Bottle Coffee", "food"),
    ("UBER",           "Uber",               "transport"),
    ("LYFT",           "Lyft",               "transport"),
    ("AMZN",           "Amazon",             "shopping"),
    ("TARGET",         "Target",             "shopping"),
    ("NETFLIX",        "Netflix",            "entertainment"),
    ("SPOTIFY",        "Spotify",            "entertainment"),
    ("HEADSPACE",      "Headspace",          "entertainment"),
    ("PLANET FITNESS", "Planet Fitness",     "health"),
    ("APPLE.COM",      "Apple iCloud",       "bills"),
    ("PG&E",           "PG&E",               "bills"),
    ("VERIZON",        "Verizon",            "bills"),
]


def clean(description: str) -> tuple[str, str]:
    """Turn 'AMZN MKTP US*2K4' into ('Amazon', 'shopping')."""
    upper = description.upper()
    for keyword, merchant, category in MERCHANT_RULES:
        if keyword in upper:
            return merchant, category
    return description.title(), "other"


def main():
    with get_connection() as conn:
        conn.execute(SCHEMA_PATH.read_text())

        # Start fresh every time this runs
        conn.execute("TRUNCATE transactions, accounts RESTART IDENTITY CASCADE")

        account_id = conn.execute(
            "INSERT INTO accounts (name, type) VALUES (%s, %s) RETURNING id",
            ("Everyday Card", "credit_card"),
        ).fetchone()[0]

        count = 0
        uncategorized = set()

        with CSV_PATH.open() as f:
            for row in csv.DictReader(f):
                merchant, category = clean(row["description"])
                if category == "other":
                    uncategorized.add(row["description"])

                amount_cents = round(float(row["amount"]) * 100)

                conn.execute(
                    """
                    INSERT INTO transactions
                        (account_id, date, merchant, amount_cents, category, raw_description)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (account_id, row["date"], merchant, amount_cents, category, row["description"]),
                )
                count += 1

    print(f"Imported {count} transactions.")
    if uncategorized:
        print(f"⚠️ No category for: {sorted(uncategorized)}")


if __name__ == "__main__":
    main()