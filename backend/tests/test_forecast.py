"""
Tests for cost forecasting endpoints:
GET /api/v1/forecast/monthly
GET /api/v1/forecast/trends
GET /api/v1/forecast/budgets
"""


def test_monthly_forecasts_returns_list(client, auth_headers, seeded_forecasts):
    """
    The monthly forecasts endpoint returns a JSON array.
    Seeded forecast records must appear in the response.
    """
    response = client.get("/api/v1/forecast/monthly", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= len(seeded_forecasts)


def test_monthly_forecasts_schema(client, auth_headers, seeded_forecasts):
    """Each forecast record contains all required schema fields."""
    response = client.get("/api/v1/forecast/monthly", headers=auth_headers)
    assert response.status_code == 200
    records = response.json()
    assert len(records) > 0
    first = records[0]
    assert "id" in first
    assert "forecast_period" in first
    assert "predicted_cost" in first
    assert "confidence_score" in first
    assert "created_at" in first


def test_monthly_forecasts_ordered_by_period(client, auth_headers, seeded_forecasts):
    """Forecast records are returned ordered by forecast_period ascending."""
    response = client.get("/api/v1/forecast/monthly", headers=auth_headers)
    assert response.status_code == 200
    records = response.json()
    periods = [r["forecast_period"] for r in records]
    assert periods == sorted(periods)


def test_monthly_forecasts_requires_auth(client):
    """Forecast endpoint rejects unauthenticated requests."""
    response = client.get("/api/v1/forecast/monthly")
    assert response.status_code == 401


def test_forecast_trends_schema(client, auth_headers, seeded_forecasts):
    """
    The trends endpoint returns a dict with parallel arrays:
    periods, values, and confidence_scores, all of equal length.
    """
    response = client.get("/api/v1/forecast/trends", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "periods" in data
    assert "values" in data
    assert "confidence_scores" in data
    assert isinstance(data["periods"], list)
    assert isinstance(data["values"], list)
    assert isinstance(data["confidence_scores"], list)
    assert len(data["periods"]) == len(data["values"])
    assert len(data["values"]) == len(data["confidence_scores"])


def test_forecast_trends_values_are_numeric(client, auth_headers, seeded_forecasts):
    """All values in the trends response are numeric (int or float)."""
    response = client.get("/api/v1/forecast/trends", headers=auth_headers)
    data = response.json()
    for v in data["values"]:
        assert isinstance(v, (int, float))
    for c in data["confidence_scores"]:
        assert isinstance(c, (int, float))


def test_budget_summary_schema(client, auth_headers, seeded_forecasts):
    """
    The budget summary endpoint returns forecasted_total,
    budget_utilization_pct, and budget_cap.
    """
    response = client.get("/api/v1/forecast/budgets", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "forecasted_total" in data
    assert "budget_utilization_pct" in data
    assert "budget_cap" in data


def test_budget_utilization_capped_at_100(client, auth_headers, seeded_forecasts):
    """Budget utilization percentage never exceeds 100.0."""
    response = client.get("/api/v1/forecast/budgets", headers=auth_headers)
    assert response.status_code == 200
    utilization = response.json()["budget_utilization_pct"]
    assert 0.0 <= utilization <= 100.0


def test_budget_summary_requires_auth(client):
    """Budget summary endpoint rejects unauthenticated requests."""
    response = client.get("/api/v1/forecast/budgets")
    assert response.status_code == 401
