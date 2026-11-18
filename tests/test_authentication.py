def test_login_success(client):
    """Test successful login with seeded admin credentials."""
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "AdminPassword123!"
    })
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert "token" in data["data"]
    assert data["data"]["user"]["role"] == "ADMIN"


def test_login_failure(client):
    """Test login failure with wrong password."""
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "WrongPassword!"
    })
    assert response.status_code == 401
    data = response.get_json()
    assert data["success"] is False
    assert data["error_code"] == "INVALID_CREDENTIALS"


def test_unauthorized_access(client):
    """Test that accessing protected endpoint without token returns 401."""
    response = client.get("/api/employees")
    assert response.status_code == 401
    data = response.get_json()
    assert data["success"] is False
    assert data["error_code"] == "UNAUTHORIZED"


def test_user_registration_and_login(client, admin_headers):
    """Test registering a new user and authenticating with new credentials."""
    reg_response = client.post("/api/auth/register", json={
        "username": "new_hr_analyst",
        "email": "analyst@enterprise.com",
        "password": "AnalystSecure123!",
        "role": "HR"
    })
    assert reg_response.status_code == 201
    reg_data = reg_response.get_json()
    assert reg_data["success"] is True
    assert reg_data["data"]["username"] == "new_hr_analyst"

    # Now login with the newly registered user
    login_response = client.post("/api/auth/login", json={
        "username": "new_hr_analyst",
        "password": "AnalystSecure123!"
    })
    assert login_response.status_code == 200
    login_data = login_response.get_json()
    assert "token" in login_data["data"]
