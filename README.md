# Expense Approval API

A REST API that routes employee expense claims to the right approver. Each claim is checked against a small set of business rules and comes back as `AUTO_APPROVE`, `MANAGER_REVIEW`, `FINANCE_REVIEW` or `INVALID`.

**Stack:** Python · FastAPI · Pydantic · PostgreSQL (psycopg 3) · pytest

## Screenshot

<!-- Add a screenshot of http://127.0.0.1:8000/docs as docs/swagger.png, then replace this comment with:
![Swagger UI showing the expense endpoints](docs/swagger.png)
-->

## Approval rules

Rules run in order. The first match wins.

| # | Condition | Result |
|---|-----------|--------|
| 1 | No employee name | `INVALID` |
| 2 | Amount greater than 50,000 | `FINANCE_REVIEW` |
| 3 | Amount of 10,000 or more | `MANAGER_REVIEW` |
| 4 | Category `EQUIPMENT` and amount of 5,000 or more | `MANAGER_REVIEW` |
| 5 | Anything else | `AUTO_APPROVE` |

Boundaries are covered by tests: exactly 50,000 is `MANAGER_REVIEW`, and `EQUIPMENT` at 4,999.99 is `AUTO_APPROVE`.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/expenses` | All expenses, each with its `approval` |
| GET | `/expenses/{id}` | One expense with `approval`. 404 if missing |
| POST | `/expenses` | Create an expense. 400 if the id exists, 422 for an invalid body |
| DELETE | `/expenses/{id}` | Delete an expense. 404 if missing |
| GET | `/summary` | Totals, counts per approval type, and amount per category |

Interactive docs are served at `/docs` (Swagger UI).

## Architecture

```
main.py          HTTP layer: routes, status codes, request validation
  ├── models.py        Pydantic model (shape of the data)
  ├── service.py       Business rules. Pure functions: no I/O, no database
  └── repository.py    The only module that talks to PostgreSQL
        └── database.py    Connection setup (reads DATABASE_URL from .env)
```

## Design decisions

- **Validation and business rules are separate.** Pydantic checks the shape of the data (types, required fields, `amount > 0`). Whether a claim is *acceptable* is a business decision, so it lives in `service.py`. A claim with no employee is still saved and shows up as `INVALID` instead of being rejected and lost. Rules can change without touching the data model.
- **One module owns the database.** Only `repository.py` contains SQL. Swapping PostgreSQL for another database would change the repository and connection code, and nothing else.
- **Parameterised queries only.** Every query uses `%s` placeholders with a tuple. User input is never formatted into SQL strings, which prevents SQL injection.
- **Money is stored as `NUMERIC(12, 2)`** in PostgreSQL, not a float.
- **Business logic is pure and tested without a database.** `service.py` has no I/O, and the API tests swap the repository for an in-memory fake.

## Getting started

Requires Python 3.10+ and a running PostgreSQL server.

```bash
git clone <this-repo-url>
cd expense-approval-api

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # then put your database password in .env
```

Create the database and table:

```bash
psql -U postgres -c "CREATE DATABASE expensedb;"
psql -U postgres -d expensedb -f data/schema.sql
```

Load the sample data and start the server:

```bash
python load_csv.py               # optional: rebuilds data/expenses.json from the CSV
python seed_db.py                # loads the sample expenses into PostgreSQL
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs.

## Sample data

`data/expenses.csv` is deliberately messy: a non-numeric amount, a negative amount, a duplicate id and a missing employee. `load_csv.py` cleans it into 13 valid records: it skips rows that can't be converted, rows with an amount of zero or less, and repeated ids (the first one wins). A missing employee is kept as `null` so the rules can mark it `INVALID`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The service tests cover every rule and boundary. The API tests cover status codes (200, 400, 404, 422) using a fake repository, so no database is needed.

## Project layout

```
main.py  models.py  service.py  repository.py  database.py
seed_db.py  load_csv.py
data/    expenses.csv  expenses.json  schema.sql
tests/   test_service.py  test_api.py
```

## About

Built while preparing for a Forward Deployed Engineer role. My weekly practice exercises are in [forward-deployed-engineer-practice](https://github.com/nithishvinolinstephen/forward-deployed-engineer-practice).

## License

[MIT](LICENSE)
