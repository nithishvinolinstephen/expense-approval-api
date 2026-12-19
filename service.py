def determine_approval(expense):
    """
    Takes one expense dict, returns one of
    INVALID, FINANCE_REVIEW, MANAGER_REVIEW, AUTO_APPROVE.
    The first matching rule wins.
    """
    employee = expense.get("employee")
    amount = expense["amount"]

    if not employee or not str(employee).strip():
        return "INVALID"
    if amount > 50000:
        return "FINANCE_REVIEW"
    if amount >= 10000:
        return "MANAGER_REVIEW"
    if expense["category"] == "EQUIPMENT" and amount >= 5000:
        return "MANAGER_REVIEW"
    return "AUTO_APPROVE"


def with_approval(expense):
    """Returns a copy of the dict with an "approval" key added."""
    expense_copy = expense.copy()
    expense_copy["approval"] = determine_approval(expense)
    return expense_copy


def summarize(expenses):
    """
    Takes a list of expense dicts, returns a summary dict with
    total_claims, total_amount, by_approval, and by_category.
    """
    by_approval = {
        "AUTO_APPROVE": 0,
        "MANAGER_REVIEW": 0,
        "FINANCE_REVIEW": 0,
        "INVALID": 0,
    }
    by_category = {}

    for expense in expenses:
        by_approval[determine_approval(expense)] += 1
        category = expense["category"]
        by_category[category] = by_category.get(category, 0) + expense["amount"]

    return {
        "total_claims": len(expenses),
        "total_amount": round(sum(e["amount"] for e in expenses), 2),
        "by_approval": by_approval,
        "by_category": {c: round(a, 2) for c, a in by_category.items()},
    }
