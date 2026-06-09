"""
Tests for cloud account management endpoints:
GET    /api/v1/cloud/accounts
POST   /api/v1/cloud/accounts
DELETE /api/v1/cloud/accounts/{id}
"""


def test_list_accounts_returns_list(client, auth_headers, test_account):
    """Listing accounts returns a JSON array containing the seeded account."""
    response = client.get("/api/v1/cloud/accounts", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    identifiers = [a["account_identifier"] for a in data]
    assert test_account.account_identifier in identifiers


def test_list_accounts_requires_auth(client):
    """Unauthenticated requests to list accounts return HTTP 401."""
    response = client.get("/api/v1/cloud/accounts")
    assert response.status_code == 401


def test_create_account_success(client, auth_headers):
    """A new account with a unique identifier is created successfully."""
    payload = {
        "provider": "azure",
        "account_name": "Production Azure",
        "account_identifier": "azure-sub-unique-001",
    }
    response = client.post("/api/v1/cloud/accounts", json=payload, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["provider"] == "azure"
    assert data["account_name"] == "Production Azure"
    assert data["account_identifier"] == "azure-sub-unique-001"
    assert "id" in data
    assert "created_at" in data


def test_create_account_duplicate_identifier(client, auth_headers, test_account):
    """Creating an account with a duplicate identifier returns HTTP 409."""
    payload = {
        "provider": "aws",
        "account_name": "Another AWS",
        "account_identifier": test_account.account_identifier,
    }
    response = client.post("/api/v1/cloud/accounts", json=payload, headers=auth_headers)
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"]


def test_delete_account_success(client, auth_headers, db):
    """An Admin user can delete an existing cloud account."""
    from app.models.cloud_accounts import CloudAccount

    account = CloudAccount(
        provider="gcp",
        account_name="Delete Me",
        account_identifier="gcp-delete-test-001",
    )
    db.add(account)
    db.commit()
    db.refresh(account)

    response = client.delete(
        f"/api/v1/cloud/accounts/{account.id}", headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == account.id


def test_delete_nonexistent_account(client, auth_headers):
    """Deleting an account that does not exist returns HTTP 404."""
    response = client.delete("/api/v1/cloud/accounts/99999", headers=auth_headers)
    assert response.status_code == 404
