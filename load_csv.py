import csv
import json
from pathlib import Path

BASE = Path(__file__).parent
CSV_PATH = BASE / "data" / "expenses.csv"
JSON_PATH = BASE / "data" / "expenses.json"


def load():
    records = []
    seen_ids = set()
    skipped = []

    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                expense_id = int(row["id"])
                amount = float(row["amount"])
            except ValueError:
                skipped.append(row["id"])
                continue

            if amount <= 0 or expense_id in seen_ids:
                skipped.append(expense_id)
                continue

            seen_ids.add(expense_id)
            records.append({
                "id": expense_id,
                "employee": row["employee"].strip() or None,
                "category": row["category"],
                "amount": amount,
                "status": "PENDING",
            })

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2)

    print(f"Loaded {len(records)}, skipped {len(skipped)} (ids {', '.join(map(str, skipped))})")


if __name__ == "__main__":
    load()
