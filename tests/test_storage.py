from datetime import date

from src.models import ExpenseCreate
from src.storage import ExpenseStore


def make_expense(**overrides):
    defaults = dict(title="Coffee", amount=4.5, category="Food", date=date(2026, 7, 1))
    defaults.update(overrides)
    return ExpenseCreate(**defaults)


def test_add_assigns_incrementing_ids():
    store = ExpenseStore()
    e1 = store.add(make_expense())
    e2 = store.add(make_expense())
    assert e1.id == 1
    assert e2.id == 2


def test_list_all_sorted_most_recent_first():
    store = ExpenseStore()
    store.add(make_expense(date=date(2026, 1, 1)))
    store.add(make_expense(date=date(2026, 6, 1)))
    results = store.list_all()
    assert results[0].date == date(2026, 6, 1)


def test_delete_returns_false_for_missing_id():
    store = ExpenseStore()
    assert store.delete(123) is False


def test_totals_by_category_groups_correctly():
    store = ExpenseStore()
    store.add(make_expense(category="Food", amount=10))
    store.add(make_expense(category="Food", amount=5))
    store.add(make_expense(category="Transport", amount=2))
    totals = store.totals_by_category()
    assert totals == {"Food": 15, "Transport": 2}


def test_clear_resets_ids():
    store = ExpenseStore()
    store.add(make_expense())
    store.clear()
    e = store.add(make_expense())
    assert e.id == 1
