"""HTTP layer: validates requests, delegates to service (rules) and repository (database)."""

from fastapi import FastAPI, HTTPException

import repository
import service
from models import Expense

app = FastAPI(title="Expense API")


@app.get("/expenses")
def list_expenses():
    return [service.with_approval(e) for e in repository.get_all_expenses()]


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    expense = repository.get_expense(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return service.with_approval(expense)


@app.post("/expenses")
def create_expense(expense: Expense):
    if repository.get_expense(expense.id) is not None:
        raise HTTPException(status_code=400, detail="Expense id already exists")
    saved = repository.add_expense(expense.model_dump())
    return service.with_approval(saved)


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int):
    if not repository.delete_expense(expense_id):
        raise HTTPException(status_code=404, detail="Expense not found")
    return {"deleted": expense_id}


@app.get("/summary")
def get_summary():
    return service.summarize(repository.get_all_expenses())
