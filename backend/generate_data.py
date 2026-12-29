"""Generate 6 months of realistic, messy bank transactions as a CSV file."""
import csv
import random
from datetime import date
from pathlib import Path

random.seed(42)  # same "random" data every time you run it

OUT = Path(__file__).parent / "data" / "sample_transactions.csv"
MONTHS = [(2026, m) for m in range(7, 13)]  # July to December 2026

# (day of month, bank description, amount, first month)
SUBSCRIPTIONS = [
    (1,  "PLANET FITNESS",   24.99, 7),
    (7,  "NETFLIX.COM",      15.49, 7),
    (12, "SPOTIFY USA",      11.99, 7),
    (20, "APPLE.COM/BILL",    2.99, 7),
    (15, "HEADSPACE*SUBSCR", 12.99, 9),  # the "forgotten" subscription
]

# (day of month, bank description, min amount, max amount)
BILLS = [
    (18, "PG&E WEBPAY",      70, 130),
    (22, "VERIZON WIRELESS", 65,  65),
]

# (bank description, min amount, max amount, times per month)
EVERYDAY = [
    ("WHOLEFDS MKT #10234", 45, 130, 3),
    ("TRADER JOE'S #552",   30,  80, 2),
    ("CHIPOTLE 2231",       11,  16, 3),
    ("SQ *BLUE BOTTLE",      5,   8, 4),
    ("UBER *TRIP",          12,  35, 3),
    ("LYFT *RIDE",          10,  28, 2),
    ("AMZN MKTP US*2K4",    15, 140, 3),
    ("TARGET 00012345",     20,  90, 1),
]

rows = []
for year, month in MONTHS:
    for day, desc, amount, start in SUBSCRIPTIONS:
        if month >= start:
            rows.append((date(year, month, day), desc, amount))
    for day, desc, low, high in BILLS:
        rows.append((date(year, month, day), desc, round(random.uniform(low, high), 2)))
    for desc, low, high, times in EVERYDAY:
        for _ in range(times):
            day = random.randint(1, 28)
            rows.append((date(year, month, day), desc, round(random.uniform(low, high), 2)))

# A duplicate charge: the same Amazon order billed twice on the same day
duplicate = (date(2026, 11, 14), "AMZN MKTP US*2K4", 64.50)
rows += [duplicate, duplicate]

# No transactions in the future
rows = [r for r in rows if r[0] <= date.today()]
rows.sort()

OUT.parent.mkdir(exist_ok=True)
with OUT.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["date", "description", "amount"])
    for d, desc, amount in rows:
        writer.writerow([d.isoformat(), desc, f"{amount:.2f}"])

print(f"Wrote {len(rows)} transactions to {OUT}")