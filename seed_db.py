import json
from pathlib import Path

from database import get_connection

JSON_PATH = Path(__file__).parent / "data" / "expenses.json"

INSERT_SQL = """
    INSERT INTO expenses (id, employee, category, amount, status)
    VALUES (%s, %s, %s, %s, %s)
"""


def seed():
    with open(JSON_PATH, encoding="utf-8") as f:
        records = json.load(f)

    with get_connection() as conn:
        with conn.cursor() as cur:
            # Clear first so running the script twice never creates duplicates
            cur.execute("DELETE FROM expenses")
            for r in records:
                cur.execute(
                    INSERT_SQL,
                    (r["id"], r["employee"], r["category"], r["amount"], r["status"]),
                )

    print(f"Seeded {len(records)} expenses")


if __name__ == "__main__":
    seed()
