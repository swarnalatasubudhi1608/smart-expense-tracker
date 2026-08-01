# Smart Expense Tracker API

A small REST API for tracking personal expenses, built with **FastAPI**.

## What it does

- **Add an expense** — `POST /expenses` (title, amount, category, date)
- **View all expenses** — `GET /expenses`
- **Filter expenses by category** — `GET /expenses?category=Food`
- **Calculate total expenses**
  - Overall — `GET /expenses/total`
  - By category — `GET /expenses/total?category=Food`
  - Grouped totals for every category — `GET /expenses/total/by-category`
- **Get a single expense** — `GET /expenses/{id}`
- **Delete an expense** — `DELETE /expenses/{id}`

Data is stored **in memory** for the lifetime of the server process (no database
required to run this). This keeps the project simple to review and test; see
`AI_NOTES.md` for the reasoning behind that choice.

Interactive API docs (Swagger UI) are available at `/docs` once the server is running.

## Project structure

```
your-repo/
  README.md
  AI_NOTES.md
  requirements.txt
  src/
    __init__.py
    main.py        # FastAPI app + routes
    models.py       # Pydantic request/response models
    storage.py       # in-memory data store
  tests/
    __init__.py
    conftest.py      # shared pytest fixtures
    test_api.py       # HTTP-level tests (via FastAPI TestClient)
    test_storage.py     # unit tests for the storage layer
```

## Requirements

- Python 3.10+

## Install

From the repository root:

```bash
python -m venv venv
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process   
.\venv\Scripts\Activate.ps1   python --version# on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the server

```bash
uvicorn src.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`. Interactive docs at
`http://127.0.0.1:8000/docs`.

### Quick manual test

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"title":"Groceries","amount":45.50,"category":"Food","date":"2026-07-15"}'

curl http://127.0.0.1:8000/expenses
curl http://127.0.0.1:8000/expenses/total
curl "http://127.0.0.1:8000/expenses?category=Food"
curl http://127.0.0.1:8000/expenses/total/by-category
```

## Run the tests

```bash
pytest tests/ -v
```

This runs 28 tests covering the HTTP API (success paths, validation errors,
filtering, totals, deletion, 404s) and the storage layer in isolation.

## Example: full request/response

**Request**

```
POST /expenses
{
  "title": "Groceries",
  "amount": 45.50,
  "category": "Food",
  "date": "2026-07-15"
}
```

**Response** (`201 Created`)

```json
{
  "id": 1,
  "title": "Groceries",
  "amount": 45.5,
  "category": "Food",
  "date": "2026-07-15"
}
```

## Design notes

- **Storage**: in-memory, single-process. This is intentional for the scope
  of this assignment — no external DB setup needed to run/review it. Swapping
  in a real database would mean replacing `src/storage.py` only; `main.py`
  and `models.py` don't know or care how storage is implemented.
- **Validation**: amounts must be greater than 0, titles/categories can't be
  blank, and dates must be valid ISO dates (`YYYY-MM-DD`) — enforced via
  Pydantic in `models.py`.
- **Category filtering** is case-insensitive (`Food` and `food` match the
  same expenses).
- **Totals for an unknown/empty category** return `0` rather than a 404 —
  an empty total is a valid answer, not an error.
