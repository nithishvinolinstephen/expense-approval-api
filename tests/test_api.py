"""API tests run against an in-memory fake repository, so no database is needed."""
import pytest
from fastapi.testclient import TestClient

import main
import repository


@pytest.fixture
def client(monkeypatch):
    store = {
        1: {"id": 1, "employee": "Asha Raman", "category": "TRAVEL", "amount": 4200.0, "status": "PENDING"},
        7: {"id": 7, "employee": None, "category": "MEALS", "amount": 1200.0, "status": "PENDING"},
        5: {"id": 5, "employee": "Elena Ruiz", "category": "TRAVEL", "amount": 52000.0, "status": "PENDING"},
    }
    monkeypatch.setattr(repository, "get_all_expenses", lambda: sorted(store.values(), key=lambda e: e["id"]))
    monkeypatch.setattr(repository, "get_expense", lambda i: store.get(i))
    monkeypatch.setattr(repository, "add_expense", lambda e: store.setdefault(e["id"], e))
    monkeypatch.setattr(repository, "delete_expense", lambda i: store.pop(i, None) is not None)
    return TestClient(main.app)


def test_list_includes_approval(client):
    body = client.get("/expenses").json()
    assert [e["id"] for e in body] == [1, 5, 7]
    assert {e["id"]: e["approval"] for e in body} == {
        1: "AUTO_APPROVE",
        5: "FINANCE_REVIEW",
        7: "INVALID",
    }


def test_get_one(client):
    assert client.get("/expenses/1").json()["approval"] == "AUTO_APPROVE"


def test_get_missing_is_404(client):
    assert client.get("/expenses/999").status_code == 404


def test_create_and_duplicate(client):
    body = {"id": 20, "employee": "Noah Fox", "category": "EQUIPMENT", "amount": 12000}
    created = client.post("/expenses", json=body)
    assert created.status_code == 200
    assert created.json()["approval"] == "MANAGER_REVIEW"
    assert client.post("/expenses", json=body).status_code == 400


@pytest.mark.parametrize(
    "body",
    [
        {"id": 21, "category": "MEALS", "amount": -5},
        {"id": 21, "category": "MEALS", "amount": 0},
        {"id": 21, "amount": 10},
        {"id": "x", "category": "MEALS", "amount": 10},
    ],
)
def test_create_bad_body_is_422(client, body):
    assert client.post("/expenses", json=body).status_code == 422


def test_delete(client):
    assert client.delete("/expenses/1").json() == {"deleted": 1}
    assert client.delete("/expenses/1").status_code == 404


def test_summary(client):
    body = client.get("/summary").json()
    assert body["total_claims"] == 3
    assert body["by_approval"]["INVALID"] == 1
