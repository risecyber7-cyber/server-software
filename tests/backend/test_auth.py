def test_register_and_login_flow(client):
    register = client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "password": "SecurePass123"},
    )
    assert register.status_code == 200
    data = register.json()
    assert "access_token" in data
    assert "refresh_token" in data

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "SecurePass123"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_profile_endpoint_requires_auth(client):
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401
