"""
Tests for restocking API endpoints (budget-based recommendations and submitted orders).
"""
from datetime import datetime, timedelta

import pytest

import main


TREND_PRIORITY = {"increasing": 0, "stable": 1, "decreasing": 2}


@pytest.fixture(autouse=True)
def clear_restock_orders():
    """Submitted orders live in a module-level list; reset it so tests stay independent."""
    main.restock_orders.clear()
    yield
    main.restock_orders.clear()


def get_recommendation(client, budget):
    response = client.get(f"/api/restocking/recommendations?budget={budget}")
    assert response.status_code == 200
    return response.json()


class TestDemandForecastCostFields:
    """Test the cost fields added to demand forecasts for restocking."""

    def test_demand_forecasts_have_cost_and_lead_time(self, client):
        """Test that every forecast includes unit_cost and lead_time_days."""
        response = client.get("/api/demand")
        assert response.status_code == 200

        data = response.json()
        assert len(data) > 0
        for forecast in data:
            assert isinstance(forecast["unit_cost"], (int, float))
            assert isinstance(forecast["lead_time_days"], int)
            assert forecast["unit_cost"] > 0
            assert forecast["lead_time_days"] > 0


class TestRestockRecommendations:
    """Test suite for GET /api/restocking/recommendations."""

    def test_recommendation_structure(self, client):
        """Test that the recommendation response has the expected fields."""
        data = get_recommendation(client, 20000)

        for field in ["budget", "items", "total_cost", "remaining_budget", "max_budget"]:
            assert field in data
        assert isinstance(data["items"], list)
        assert len(data["items"]) > 0

        for item in data["items"]:
            for field in ["sku", "name", "trend", "quantity", "forecasted_demand",
                          "unit_cost", "line_total", "lead_time_days", "is_partial"]:
                assert field in item
            assert isinstance(item["quantity"], int)
            assert item["quantity"] >= 1
            assert abs(item["line_total"] - item["quantity"] * item["unit_cost"]) < 0.01

    def test_zero_budget_returns_no_items(self, client):
        """Test that a zero budget recommends nothing but still reports max_budget."""
        data = get_recommendation(client, 0)

        assert data["items"] == []
        assert data["total_cost"] == 0
        assert data["max_budget"] > 0

    def test_max_budget_restocks_everything(self, client):
        """Test that max_budget buys every forecast item at full quantity."""
        max_budget = get_recommendation(client, 0)["max_budget"]
        forecasts = client.get("/api/demand").json()

        data = get_recommendation(client, max_budget)

        assert len(data["items"]) == len(forecasts)
        assert all(not item["is_partial"] for item in data["items"])
        assert all(item["quantity"] == item["forecasted_demand"] for item in data["items"])
        assert abs(data["total_cost"] - max_budget) < 0.01

    def test_max_budget_matches_forecast_costs(self, client):
        """Test that max_budget equals the full cost of every forecast."""
        forecasts = client.get("/api/demand").json()
        expected = sum(f["forecasted_demand"] * f["unit_cost"] for f in forecasts)

        data = get_recommendation(client, 0)
        assert abs(data["max_budget"] - expected) < 0.01

    def test_negative_budget_rejected(self, client):
        """Test that a negative budget is a validation error."""
        response = client.get("/api/restocking/recommendations?budget=-1")
        assert response.status_code == 422

    @pytest.mark.parametrize("budget", [100, 5000, 20000, 45000])
    def test_total_cost_within_budget(self, client, budget):
        """Test that recommendations never exceed the budget and remaining is consistent."""
        data = get_recommendation(client, budget)

        assert data["total_cost"] <= budget + 0.01
        assert abs(data["remaining_budget"] - (budget - data["total_cost"])) < 0.01
        assert abs(data["total_cost"] - sum(i["line_total"] for i in data["items"])) < 0.01

    def test_items_ranked_by_trend(self, client):
        """Test that increasing items come before stable, and stable before decreasing."""
        max_budget = get_recommendation(client, 0)["max_budget"]
        data = get_recommendation(client, max_budget)

        ranks = [TREND_PRIORITY[item["trend"]] for item in data["items"]]
        assert ranks == sorted(ranks)

    @pytest.mark.parametrize("budget", [5000, 20000, 45000])
    def test_budget_is_used_greedily(self, client, budget):
        """Test that whatever is left over can't buy one more unit of any item not fully restocked."""
        data = get_recommendation(client, budget)
        forecasts = client.get("/api/demand").json()
        bought = {item["sku"]: item for item in data["items"]}

        for forecast in forecasts:
            item = bought.get(forecast["item_sku"])
            if item is None or item["is_partial"]:
                assert data["remaining_budget"] < forecast["unit_cost"]

    def test_infinite_budget_rejected(self, client):
        """Test that 'inf' is a validation error rather than a server crash."""
        response = client.get("/api/restocking/recommendations?budget=inf")
        assert response.status_code == 422

    def test_partial_line_then_cheaper_item(self, client, monkeypatch):
        """Test that after a partial line the walk continues and still buys a cheaper item that fits."""
        forecasts = [
            {"id": "a", "item_sku": "EXP-1", "item_name": "Expensive", "current_demand": 10,
             "forecasted_demand": 20, "trend": "increasing", "period": "Next 30 days",
             "unit_cost": 100.0, "lead_time_days": 5},
            {"id": "b", "item_sku": "CHP-1", "item_name": "Cheap", "current_demand": 10,
             "forecasted_demand": 10, "trend": "stable", "period": "Next 30 days",
             "unit_cost": 5.0, "lead_time_days": 3},
        ]
        monkeypatch.setattr(main, "demand_forecasts", forecasts)

        # 250 buys 2 of EXP-1 (partial, 50 left), then all 10 of CHP-1 for exactly 50
        data = get_recommendation(client, 250)
        items = {i["sku"]: i for i in data["items"]}

        assert items["EXP-1"]["quantity"] == 2
        assert items["EXP-1"]["is_partial"] is True
        assert items["CHP-1"]["quantity"] == 10
        assert items["CHP-1"]["is_partial"] is False
        assert data["remaining_budget"] == 0

    def test_partial_flag_matches_quantity(self, client):
        """Test that is_partial is set exactly when quantity is below the forecast."""
        data = get_recommendation(client, 20000)

        for item in data["items"]:
            assert item["is_partial"] == (item["quantity"] < item["forecasted_demand"])


class TestRestockOrders:
    """Test suite for POST/GET /api/restocking/orders."""

    def test_no_orders_initially(self, client):
        """Test that the order list starts empty."""
        response = client.get("/api/restocking/orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_restock_order(self, client):
        """Test placing an order returns 201 with the recommended items."""
        recommendation = get_recommendation(client, 20000)

        response = client.post("/api/restocking/orders", json={"budget": 20000})
        assert response.status_code == 201

        order = response.json()
        assert order["order_number"] == "RST-0001"
        assert order["status"] == "Submitted"
        assert order["budget"] == 20000
        assert order["items"] == recommendation["items"]
        assert abs(order["total_cost"] - recommendation["total_cost"]) < 0.01

    def test_order_lead_time_calculation(self, client):
        """Test that lead time is the slowest item and expected delivery follows from it."""
        order = client.post("/api/restocking/orders", json={"budget": 20000}).json()

        assert order["lead_time_days"] == max(i["lead_time_days"] for i in order["items"])

        order_date = datetime.fromisoformat(order["order_date"])
        expected_delivery = datetime.fromisoformat(order["expected_delivery"])
        assert expected_delivery - order_date == timedelta(days=order["lead_time_days"])

    def test_submitted_orders_listed_newest_first(self, client):
        """Test that GET lists submitted orders with the newest first."""
        client.post("/api/restocking/orders", json={"budget": 5000})
        client.post("/api/restocking/orders", json={"budget": 10000})

        response = client.get("/api/restocking/orders")
        assert response.status_code == 200

        data = response.json()
        assert [o["order_number"] for o in data] == ["RST-0002", "RST-0001"]

    def test_order_with_zero_budget_rejected(self, client):
        """Test that a budget too small for any item returns 400 and stores nothing."""
        response = client.post("/api/restocking/orders", json={"budget": 0})
        assert response.status_code == 400
        assert "detail" in response.json()

        assert client.get("/api/restocking/orders").json() == []

    def test_order_with_negative_budget_rejected(self, client):
        """Test that a negative budget is a validation error."""
        response = client.post("/api/restocking/orders", json={"budget": -50})
        assert response.status_code == 422

    def test_order_with_infinite_budget_rejected(self, client):
        """Test that an overflowing budget in the body is a validation error, not a 500."""
        response = client.post(
            "/api/restocking/orders",
            content='{"budget": 1e999}',
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 422

    def test_order_missing_budget_rejected(self, client):
        """Test that a request without a budget is a validation error."""
        response = client.post("/api/restocking/orders", json={})
        assert response.status_code == 422
