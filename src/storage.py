"""In-memory storage for expenses.

Kept as its own module (rather than baked into main.py) so it can be
unit-tested directly and swapped for a real database later without
touching the API layer.
"""

from itertools import count
from typing import Dict, List, Optional

from .models import Expense, ExpenseCreate


class ExpenseStore:
    def __init__(self) -> None:
        self._expenses: Dict[int, Expense] = {}
        self._id_counter = count(1)

    def add(self, payload: ExpenseCreate) -> Expense:
        new_id = next(self._id_counter)
        expense = Expense(id=new_id, **payload.model_dump())
        self._expenses[new_id] = expense
        return expense

    def list_all(self, category: Optional[str] = None) -> List[Expense]:
        items = list(self._expenses.values())
        if category is not None:
            items = [e for e in items if e.category.lower() == category.lower()]
        # Most recent first, then by id for stable ordering within a date
        return sorted(items, key=lambda e: (e.date, e.id), reverse=True)

    def get(self, expense_id: int) -> Optional[Expense]:
        return self._expenses.get(expense_id)

    def delete(self, expense_id: int) -> bool:
        if expense_id in self._expenses:
            del self._expenses[expense_id]
            return True
        return False

    def total(self, category: Optional[str] = None) -> float:
        items = self.list_all(category=category)
        return round(sum(e.amount for e in items), 2)

    def totals_by_category(self) -> Dict[str, float]:
        totals: Dict[str, float] = {}
        for e in self._expenses.values():
            totals[e.category] = round(totals.get(e.category, 0) + e.amount, 2)
        return totals

    def clear(self) -> None:
        """Used by tests to reset state between test cases."""
        self._expenses.clear()
        self._id_counter = count(1)


# Single shared store used by the API (simple in-memory persistence
# for the lifetime of the process).
store = ExpenseStore()
