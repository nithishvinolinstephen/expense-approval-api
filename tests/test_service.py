import pytest

import service


def claim(amount, category="TRAVEL", employee="Asha Raman"):
    return {"id": 1, "employee": employee, "category": category, "amount": amount}


@pytest.mark.parametrize(
    "expense, expected",
    [
        (claim(100, employee=None), "INVALID"),
        (claim(100, employee=""), "INVALID"),
        (claim(100, employee="   "), "INVALID"),
        (claim(75000, "EQUIPMENT", employee=None), "INVALID"),  # rule 1 beats rule 2
        (claim(50000.01), "FINANCE_REVIEW"),
        (claim(50000), "MANAGER_REVIEW"),
        (claim(10000), "MANAGER_REVIEW"),
        (claim(9999.99, "TRAINING"), "AUTO_APPROVE"),
        (claim(5000, "EQUIPMENT"), "MANAGER_REVIEW"),
        (claim(4999.99, "EQUIPMENT"), "AUTO_APPROVE"),
        (claim(5000, "MEALS"), "AUTO_APPROVE"),
        (claim(850.5, "MEALS"), "AUTO_APPROVE"),
    ],
)
def test_determine_approval(expense, expected):
    assert service.determine_approval(expense) == expected


def test_with_approval_returns_copy():
    original = claim(100)
    result = service.with_approval(original)
    assert result["approval"] == "AUTO_APPROVE"
    assert "approval" not in original


def test_summarize():
    expenses = [
        claim(4200, "TRAVEL"),
        claim(850.5, "MEALS"),
        claim(52000, "TRAVEL"),
        claim(1200, "MEALS", employee=None),
    ]
    summary = service.summarize(expenses)
    assert summary["total_claims"] == 4
    assert summary["total_amount"] == 58250.5
    assert summary["by_approval"] == {
        "AUTO_APPROVE": 2,
        "MANAGER_REVIEW": 0,
        "FINANCE_REVIEW": 1,
        "INVALID": 1,
    }
    assert summary["by_category"] == {"TRAVEL": 56200.0, "MEALS": 2050.5}


def test_summarize_empty():
    summary = service.summarize([])
    assert summary["total_claims"] == 0
    assert summary["total_amount"] == 0
    assert all(v == 0 for v in summary["by_approval"].values())
    assert summary["by_category"] == {}
