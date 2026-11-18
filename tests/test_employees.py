def test_create_employee_success(client, admin_headers):
    """Test successful employee creation."""
    payload = {
        "employee_id": "EMP_CREATE_101",
        "employee_name": "Rajesh Kumar",
        "email": "rajesh.create101@enterprise.com",
        "department": "Engineering",
        "designation": "Staff Engineer",
        "joining_date": "2025-03-01",
        "employment_status": "ACTIVE",
        "location": "Bangalore",
        "manager": "Anita Sharma"
    }
    response = client.post("/api/employees", json=payload, headers=admin_headers)
    assert response.status_code == 201
    data = response.get_json()
    assert data["success"] is True
    assert data["data"]["employee_id"] == "EMP_CREATE_101"
    assert data["data"]["employee_name"] == "Rajesh Kumar"


def test_create_duplicate_employee(client, admin_headers):
    """Test that creating employee with duplicate ID or email fails with 400."""
    # Duplicate ID
    payload = {
        "employee_id": "EMP_CREATE_101",
        "employee_name": "Another Rajesh",
        "email": "another.rajesh@enterprise.com",
        "department": "Engineering",
        "designation": "Engineer",
        "joining_date": "2025-03-01"
    }
    response = client.post("/api/employees", json=payload, headers=admin_headers)
    assert response.status_code == 400
    data = response.get_json()
    assert data["success"] is False
    assert "already exists" in data["message"].lower()

    # Duplicate Email
    payload["employee_id"] = "EMP_CREATE_102"
    payload["email"] = "rajesh.create101@enterprise.com"  # Same email as EMP_CREATE_101
    response = client.post("/api/employees", json=payload, headers=admin_headers)
    assert response.status_code == 400


def test_create_employee_invalid_data(client, admin_headers):
    """Test validation errors for missing fields and bad formats."""
    # Invalid Email
    response = client.post("/api/employees", json={
        "employee_id": "EMP103",
        "employee_name": "Test User",
        "email": "not-an-email",
        "department": "HR",
        "designation": "Manager",
        "joining_date": "2025-01-01"
    }, headers=admin_headers)
    assert response.status_code == 400
    assert "email" in response.get_json()["message"].lower()

    # Invalid Date
    response = client.post("/api/employees", json={
        "employee_id": "EMP104",
        "employee_name": "Test User",
        "email": "valid@enterprise.com",
        "department": "HR",
        "designation": "Manager",
        "joining_date": "01/01/2025"  # Bad format
    }, headers=admin_headers)
    assert response.status_code == 400


def test_get_and_search_employees(client, admin_headers):
    """Test retrieving, searching, and filtering employees."""
    # Create another employee in Finance
    client.post("/api/employees", json={
        "employee_id": "EMP201",
        "employee_name": "Sunita Patel",
        "email": "sunita.patel@enterprise.com",
        "department": "Finance",
        "designation": "Finance Analyst",
        "joining_date": "2025-04-15"
    }, headers=admin_headers)

    # Search by ID
    res = client.get("/api/employees?query=EMP201", headers=admin_headers)
    assert res.status_code == 200
    items = res.get_json()["data"]
    assert any(emp["employee_id"] == "EMP201" for emp in items)

    # Filter by department
    res = client.get("/api/employees?department=Finance", headers=admin_headers)
    assert res.status_code == 200
    items = res.get_json()["data"]
    assert all(emp["department"] == "Finance" for emp in items)


def test_update_employee(client, admin_headers):
    """Test updating employee details."""
    res = client.put("/api/employees/EMP_CREATE_101", json={
        "designation": "Principal Engineer",
        "location": "Remote"
    }, headers=admin_headers)
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["designation"] == "Principal Engineer"
    assert data["location"] == "Remote"


def test_deactivate_employee(client, admin_headers):
    """Test deactivating an employee."""
    res = client.delete("/api/employees/EMP201", headers=admin_headers)
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert data["employment_status"] == "INACTIVE"
