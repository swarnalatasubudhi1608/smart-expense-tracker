"""Smart Expense Tracker API.

Run with:
    uvicorn src.main:app --reload
"""

from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query, status

from .models import CategoryTotal, Expense, ExpenseCreate
from .storage import store

app = FastAPI(
    title="Smart Expense Tracker API",
    description="A small REST API to track personal expenses.",
    version="1.0.0",
)


@app.get("/", tags=["meta"])
def root():
    return {"message": "Smart Expense Tracker API. See /docs for interactive API docs."}


@app.post("/expenses", response_model=Expense, status_code=status.HTTP_201_CREATED, tags=["expenses"])
def add_expense(payload: ExpenseCreate):
    """Add a new expense."""
    return store.add(payload)


@app.get("/expenses", response_model=List[Expense], tags=["expenses"])
def list_expenses(
    category: Optional[str] = Query(
        default=None, description="Filter expenses by category (case-insensitive)"
    )
):
    """View all expenses, optionally filtered by category."""
    return store.list_all(category=category)


@app.get("/expenses/total", tags=["totals"])
def get_total(
    category: Optional[str] = Query(
        default=None, description="If provided, total is limited to this category"
    )
):
    """Calculate the total of all expenses, or total for a single category.

    A category with no matching expenses simply returns a total of 0
    rather than a 404 -- an empty total is a valid answer, not an error.
    """
    return {"category": category, "total": store.total(category=category)}


@app.get("/expenses/total/by-category", response_model=List[CategoryTotal], tags=["totals"])
def get_totals_by_category():
    """Calculate totals grouped by category."""
    totals = store.totals_by_category()
    return [CategoryTotal(category=cat, total=amt) for cat, amt in sorted(totals.items())]


@app.get("/expenses/{expense_id}", response_model=Expense, tags=["expenses"])
def get_expense(expense_id: int):
    """Fetch a single expense by id."""
    expense = store.get(expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return expense


@app.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["expenses"])
def delete_expense(expense_id: int):
    """Delete an expense by id."""
    deleted = store.delete(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Expense {expense_id} not found")
    return None
