"""
Tests for optimization intelligence endpoints:
GET /api/v1/optimization/recommendations
GET /api/v1/optimization/savings
GET /api/v1/optimization/anomalies
"""


def test_recommendations_returns_list(client, auth_headers, seeded_recommendations):
    """
    The recommendations endpoint returns a JSON array.
    Seeded records must appear in the response.
    """
    response = client.get(
        "/api/v1/optimization/recommendations", headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= len(seeded_recommendations)


def test_recommendations_schema(client, auth_headers, seeded_recommendations):
    """Each recommendation record contains the required schema fields."""
    response = client.get(
        "/api/v1/optimization/recommendations", headers=auth_headers
    )
    assert response.status_code == 200
    records = response.json()
    assert len(records) > 0
    first = records[0]
    assert "id" in first
    assert "recommendation_type" in first
    assert "estimated_savings" in first
    assert "recommendation_payload" in first
    assert "created_at" in first


def test_recommendations_requires_auth(client):
    """Recommendations endpoint rejects unauthenticated requests."""
    response = client.get("/api/v1/optimization/recommendations")
    assert response.status_code == 401


def test_savings_returns_float(client, auth_headers, seeded_recommendations):
    """
    The savings endpoint returns a dict with total_estimated_savings as a float.
    The value should reflect the sum of all seeded recommendation savings.
    """
    response = client.get("/api/v1/optimization/savings", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_estimated_savings" in data
    assert isinstance(data["total_estimated_savings"], (int, float))
    assert data["total_estimated_savings"] >= 0


def test_savings_computation(client, auth_headers, seeded_recommendations):
    """
    The total savings must equal the sum of estimated_savings
    across all seeded recommendations.
    """
    expected = sum(r.estimated_savings for r in seeded_recommendations)
    response = client.get("/api/v1/optimization/savings", headers=auth_headers)
    assert response.status_code == 200
    actual = response.json()["total_estimated_savings"]
    assert abs(actual - expected) < 0.01


def test_anomalies_returns_list(client, auth_headers, seeded_anomalies):
    """The anomalies endpoint returns a JSON array of anomaly events."""
    response = client.get("/api/v1/optimization/anomalies", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= len(seeded_anomalies)


def test_anomalies_schema(client, auth_headers, seeded_anomalies):
    """Each anomaly record contains the required schema fields."""
    response = client.get("/api/v1/optimization/anomalies", headers=auth_headers)
    assert response.status_code == 200
    records = response.json()
    assert len(records) > 0
    first = records[0]
    assert "id" in first
    assert "anomaly_type" in first
    assert "anomaly_score" in first
    assert "detected_at" in first


def test_anomalies_limit_parameter(client, auth_headers, seeded_anomalies):
    """The limit query parameter correctly caps returned anomaly records."""
    response = client.get(
        "/api/v1/optimization/anomalies",
        headers=auth_headers,
        params={"limit": 1},
    )
    assert response.status_code == 200
    assert len(response.json()) <= 1


def test_anomalies_requires_auth(client):
    """Anomalies endpoint rejects unauthenticated requests."""
    response = client.get("/api/v1/optimization/anomalies")
    assert response.status_code == 401
