"""
Tests for authentication endpoints:
POST /api/v1/auth/register
POST /api/v1/auth/login
GET  /api/v1/auth/me
"""


def test_register_success(client):
    """A new user can register with valid credentials."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "password": "securepassword",
            "role": "Viewer",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "jane@example.com"
    assert data["name"] == "Jane Doe"
    assert data["role"] == "Viewer"
    assert "password_hash" not in data
    assert "id" in data


def test_register_duplicate_email(client, test_user):
    """Registering with an existing email returns HTTP 400."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Duplicate",
            "email": test_user.email,
            "password": "anotherpassword",
        },
    )
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"].lower()


def test_login_success(client, test_user):
    """A registered user can obtain an access token with correct credentials."""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": test_user.email, "password": "testpassword123"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert len(data["access_token"]) > 20


def test_login_wrong_password(client, test_user):
    """Login with an incorrect password returns HTTP 400."""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": test_user.email, "password": "wrongpassword"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 400


def test_login_nonexistent_user(client):
    """Login with an email that does not exist returns HTTP 400."""
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "ghost@nowhere.com", "password": "anything"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 400


def test_get_me_authenticated(client, auth_headers, test_user):
    """An authenticated user can retrieve their own profile."""
    response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user.email
    assert data["name"] == test_user.name
    assert data["role"] == test_user.role


def test_get_me_no_token(client):
    """Accessing /me without a token returns HTTP 401."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_get_me_invalid_token(client):
    """Accessing /me with a malformed token returns HTTP 401."""
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer thisisnotavalidjwt"},
    )
    assert response.status_code == 401
