"""
Tests for platform monitoring endpoints:
GET /monitoring/health          (top-level, no auth required)
GET /api/v1/monitoring/health   (versioned, no auth required)
GET /api/v1/monitoring/metrics  (Prometheus metrics)
"""


def test_root_health_check_status(client):
    """
    The top-level health check returns HTTP 200 with status=healthy.
    This endpoint is consumed by load balancer probes and must never
    require authentication.
    """
    response = client.get("/monitoring/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_root_health_check_version(client):
    """Health check response includes a version field."""
    response = client.get("/monitoring/health")
    assert response.status_code == 200
    data = response.json()
    assert "version" in data
    assert isinstance(data["version"], str)
    assert len(data["version"]) > 0


def test_versioned_health_check_status(client):
    """
    The versioned health check endpoint (/api/v1/monitoring/health)
    also returns HTTP 200 with status=healthy and db_status.
    """
    response = client.get("/api/v1/monitoring/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_versioned_health_check_db_field(client):
    """The versioned health check includes a db_status field."""
    response = client.get("/api/v1/monitoring/health")
    assert response.status_code == 200
    data = response.json()
    assert "db_status" in data
    assert data["db_status"] in ("healthy", "unreachable")


def test_metrics_endpoint_returns_200(client):
    """
    The /api/v1/monitoring/metrics endpoint returns HTTP 200
    with Prometheus text exposition format content.
    """
    response = client.get("/api/v1/monitoring/metrics")
    assert response.status_code == 200


def test_metrics_content_type(client):
    """
    The metrics endpoint content type matches the Prometheus
    text-based exposition format.
    """
    response = client.get("/api/v1/monitoring/metrics")
    content_type = response.headers.get("content-type", "")
    assert "text/plain" in content_type or "application/openmetrics-text" in content_type
