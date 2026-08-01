def test_root(client):
    resp = client.get("/")
    assert resp.status_code == 200


class TestAddExpense:
    def test_add_expense_success(self, client, sample_expense):
        resp = client.post("/expenses", json=sample_expense)
        assert resp.status_code == 201
        body = resp.json()
        assert body["id"] == 1
        assert body["title"] == "Groceries"
        assert body["amount"] == 45.50
        assert body["category"] == "Food"
        assert body["date"] == "2026-07-15"

    def test_add_expense_ids_increment(self, client, sample_expense):
        first = client.post("/expenses", json=sample_expense).json()
        second = client.post("/expenses", json=sample_expense).json()
        assert second["id"] == first["id"] + 1

    def test_add_expense_rejects_negative_amount(self, client, sample_expense):
        sample_expense["amount"] = -10
        resp = client.post("/expenses", json=sample_expense)
        assert resp.status_code == 422

    def test_add_expense_rejects_zero_amount(self, client, sample_expense):
        sample_expense["amount"] = 0
        resp = client.post("/expenses", json=sample_expense)
        assert resp.status_code == 422

    def test_add_expense_rejects_blank_title(self, client, sample_expense):
        sample_expense["title"] = "   "
        resp = client.post("/expenses", json=sample_expense)
        assert resp.status_code == 422

    def test_add_expense_rejects_invalid_date(self, client, sample_expense):
        sample_expense["date"] = "not-a-date"
        resp = client.post("/expenses", json=sample_expense)
        assert resp.status_code == 422

    def test_add_expense_rejects_missing_field(self, client, sample_expense):
        del sample_expense["category"]
        resp = client.post("/expenses", json=sample_expense)
        assert resp.status_code == 422


class TestListExpenses:
    def test_list_empty(self, client):
        resp = client.get("/expenses")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_all(self, client, sample_expense):
        client.post("/expenses", json=sample_expense)
        other = {**sample_expense, "title": "Bus ticket", "category": "Transport", "amount": 3.0}
        client.post("/expenses", json=other)

        resp = client.get("/expenses")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_filter_by_category(self, client, sample_expense):
        client.post("/expenses", json=sample_expense)
        other = {**sample_expense, "title": "Bus ticket", "category": "Transport", "amount": 3.0}
        client.post("/expenses", json=other)

        resp = client.get("/expenses", params={"category": "Food"})
        assert resp.status_code == 200
        results = resp.json()
        assert len(results) == 1
        assert results[0]["title"] == "Groceries"

    def test_filter_by_category_case_insensitive(self, client, sample_expense):
        client.post("/expenses", json=sample_expense)
        resp = client.get("/expenses", params={"category": "food"})
        assert len(resp.json()) == 1

    def test_filter_by_unknown_category_returns_empty(self, client, sample_expense):
        client.post("/expenses", json=sample_expense)
        resp = client.get("/expenses", params={"category": "Nonexistent"})
        assert resp.status_code == 200
        assert resp.json() == []

    def test_get_single_expense(self, client, sample_expense):
        created = client.post("/expenses", json=sample_expense).json()
        resp = client.get(f"/expenses/{created['id']}")
        assert resp.status_code == 200
        assert resp.json()["title"] == "Groceries"

    def test_get_single_expense_not_found(self, client):
        resp = client.get("/expenses/999")
        assert resp.status_code == 404


class TestTotals:
    def test_total_empty(self, client):
        resp = client.get("/expenses/total")
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_total_overall(self, client, sample_expense):
        client.post("/expenses", json=sample_expense)  # 45.50
        client.post("/expenses", json={**sample_expense, "amount": 10.25})
        resp = client.get("/expenses/total")
        assert resp.json()["total"] == 55.75

    def test_total_by_single_category(self, client, sample_expense):
        client.post("/expenses", json=sample_expense)  # Food, 45.50
        client.post("/expenses", json={**sample_expense, "category": "Transport", "amount": 3.0})
        resp = client.get("/expenses/total", params={"category": "Food"})
        assert resp.json()["total"] == 45.50

    def test_total_for_unknown_category_is_zero(self, client, sample_expense):
        client.post("/expenses", json=sample_expense)
        resp = client.get("/expenses/total", params={"category": "Nonexistent"})
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_totals_by_category(self, client, sample_expense):
        client.post("/expenses", json=sample_expense)  # Food, 45.50
        client.post("/expenses", json={**sample_expense, "amount": 4.50})  # Food again
        client.post("/expenses", json={**sample_expense, "category": "Transport", "amount": 3.0})

        resp = client.get("/expenses/total/by-category")
        assert resp.status_code == 200
        totals = {row["category"]: row["total"] for row in resp.json()}
        assert totals["Food"] == 50.0
        assert totals["Transport"] == 3.0


class TestDeleteExpense:
    def test_delete_existing_expense(self, client, sample_expense):
        created = client.post("/expenses", json=sample_expense).json()
        resp = client.delete(f"/expenses/{created['id']}")
        assert resp.status_code == 204

        # confirm it's actually gone
        resp = client.get(f"/expenses/{created['id']}")
        assert resp.status_code == 404

    def test_delete_nonexistent_expense_returns_404(self, client):
        resp = client.delete("/expenses/999")
        assert resp.status_code == 404

    def test_delete_removes_from_totals(self, client, sample_expense):
        created = client.post("/expenses", json=sample_expense).json()
        client.delete(f"/expenses/{created['id']}")
        resp = client.get("/expenses/total")
        assert resp.json()["total"] == 0
