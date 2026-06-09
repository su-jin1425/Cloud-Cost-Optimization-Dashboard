"""
Tests for cost analytics endpoints:
GET /api/v1/costs/overview
GET /api/v1/costs/aws
GET /api/v1/costs/azure
GET /api/v1/costs/gcp
GET /api/v1/costs/kubernetes
"""


def test_cost_overview_schema(client, auth_headers, seeded_costs):
    """
    The cost overview endpoint returns all required schema fields.
    Validates field presence and correct types.
    """
    response = client.get("/api/v1/costs/overview", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_cost_mtd" in data
    assert "total_cost_previous_month" in data
    assert "month_over_month_change_pct" in data
    assert "by_provider" in data
    assert "by_service" in data
    assert isinstance(data["total_cost_mtd"], float)
    assert isinstance(data["by_provider"], dict)
    assert isinstance(data["by_service"], dict)


def test_cost_overview_requires_auth(client):
    """Cost overview endpoint rejects unauthenticated requests."""
    response = client.get("/api/v1/costs/overview")
    assert response.status_code == 401


def test_aws_costs_returns_list(client, auth_headers, seeded_costs):
    """
    The AWS costs endpoint returns a JSON array.
    Records may be empty if no AWS accounts are linked — the endpoint
    must still return 200 with a list.
    """
    response = client.get("/api/v1/costs/aws", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_azure_costs_returns_list(client, auth_headers):
    """The Azure costs endpoint returns a JSON array."""
    response = client.get("/api/v1/costs/azure", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_gcp_costs_returns_list(client, auth_headers):
    """The GCP costs endpoint returns a JSON array."""
    response = client.get("/api/v1/costs/gcp", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_aws_costs_pagination(client, auth_headers, seeded_costs):
    """
    The costs endpoint respects skip and limit query parameters.
    Requesting limit=5 should return at most 5 records.
    """
    response = client.get(
        "/api/v1/costs/aws", headers=auth_headers, params={"skip": 0, "limit": 5}
    )
    assert response.status_code == 200
    assert len(response.json()) <= 5


def test_kubernetes_costs_schema(client, auth_headers):
    """
    The Kubernetes costs endpoint returns a dict with the expected keys:
    clusters, namespace_totals, records.
    """
    response = client.get("/api/v1/costs/kubernetes", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "clusters" in data
    assert "namespace_totals" in data
    assert "records" in data
    assert isinstance(data["clusters"], list)
    assert isinstance(data["namespace_totals"], dict)
    assert isinstance(data["records"], list)


def test_kubernetes_costs_requires_auth(client):
    """Kubernetes costs endpoint rejects unauthenticated requests."""
    response = client.get("/api/v1/costs/kubernetes")
    assert response.status_code == 401
