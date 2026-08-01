# AI Notes

## 1. What was AI-generated vs. hand-written

This project was built with Claude (Anthropic) doing the great majority of the
initial code generation — the FastAPI app (`src/main.py`), the Pydantic models
(`src/models.py`), the in-memory storage layer (`src/storage.py`), and the
full test suite (`tests/test_api.py`, `tests/test_storage.py`, `tests/conftest.py`)
were all first-drafted by AI from the assignment description.

What was driven by hand rather than left to the AI's defaults:

- **The project structure** (`src/` / `tests/` split, required top-level files)
  was specified explicitly to match the submission requirements, not left for
  the AI to guess.
- **The storage design decision** (in-memory `dict` behind a small `ExpenseStore`
  class, rather than SQLite or a JSON file) was a deliberate choice for this
  assignment's scope — see "rejected suggestions" below.
- **Validation rules** (amount must be `> 0`, title/category can't be blank)
  were specified explicitly rather than accepting whatever the AI defaulted to,
  since the original generation only rejected negative amounts, not zero.
- **README commands were manually run**, not just generated — see next section.

## 2. What was validated, tested, or changed, and why

- Ran the full test suite (`pytest tests/ -v`) on a clean virtualenv install
  before finalizing — all 28 tests pass. This matters because AI-generated
  tests can be self-confirming (testing the implementation as written rather
  than the spec) if you don't also sanity-check them against the actual
  requirements by hand.
- Manually started the server (`uvicorn src.main:app`) and exercised it with
  `curl` for add / list / total, to confirm the OpenAPI-driven request/response
  shapes actually work outside of the test client, not just inside it.
- Reviewed and edited `GET /expenses/total`: the first AI draft had a dead
  no-op `if` block left over from an earlier version of the logic (checking
  for "category exists" before returning a total) that didn't actually affect
  behavior but was confusing and pointless. Removed it and replaced with a
  one-line comment explaining that an empty/unknown category correctly
  returns `0`, not a `404`.
- Checked that category filtering is case-insensitive on purpose (`Food` vs
  `food`), since the original draft did an exact string match — added a test
  for this and fixed the implementation in `storage.py`.
- Verified the install/run/test commands in `README.md` by actually running
  them from a fresh `python3 -m venv .venv` on a clean checkout, rather than
  trusting the AI-generated instructions to be correct as written.

## 3. AI suggestions considered but not used

- **SQLite/file-based persistence**: the AI's first pass over-engineered this
  with a small SQLite layer and migration setup. For an assignment of this
  scope, that adds install/setup friction (extra files, needing to reset
  state between test runs) for no real benefit — an in-memory store is
  simpler to read, review, and test, and the storage layer is isolated
  behind `ExpenseStore` so swapping in a real DB later is a contained change.
- **UUID expense IDs**: suggested at one point for "production-readiness."
  Rejected — auto-incrementing integer IDs are easier to reason about and
  test (`assert e["id"] == 1`), and nothing in the assignment calls for
  globally unique IDs.
- **A generic `/expenses/search` endpoint** with multiple optional filters
  (date range, amount range, text search) was suggested as a "nice to have."
  Rejected as scope creep — the assignment asks specifically for category
  filtering and totals, and adding unrequested surface area makes the API
  harder to review against the spec.
- **Returning `404` for a total on an unknown category**: an early draft did
  this. Rejected in favor of returning `total: 0` — a category simply having
  no expenses is a normal, valid state, not an error condition.
