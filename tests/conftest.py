import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.storage import store


@pytest.fixture(autouse=True)
def reset_store():
    """Ensure each test starts with a clean, empty expense store."""
    store.clear()
    yield
    store.clear()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def sample_expense():
    return {
        "title": "Groceries",
        "amount": 45.50,
        "category": "Food",
        "date": "2026-07-15",
    }
