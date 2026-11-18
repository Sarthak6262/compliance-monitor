import pytest
from app.services.employee_service import EmployeeService


@pytest.fixture(autouse=True)
def ensure_dashboard_data(app):
    with app.app_context():
        if not EmployeeService.get_employee("EMP_DASH_01"):
            EmployeeService.create_employee({
                "employee_id": "EMP_DASH_01",
                "employee_name": "Dashboard Tester",
                "email": "dash@test.com",
                "department": "Engineering",
                "designation": "Staff Engineer",
                "joining_date": "2025-01-01",
                "employment_status": "ACTIVE"
            })


def test_dashboard_overview_api(client, hr_headers):
    """Test HR dashboard overview metrics API."""
    res = client.get("/api/dashboard/overview", headers=hr_headers)
    assert res.status_code == 200
    data = res.get_json()["data"]
    assert "total_employees" in data
    assert "average_compliance_score" in data
    assert "missing_documents" in data
    assert "pending_verification" in data


def test_dashboard_departments_api(client, hr_headers):
    """Test department-level compliance metrics API."""
    res = client.get("/api/dashboard/departments", headers=hr_headers)
    assert res.status_code == 200
    departments = res.get_json()["data"]
    assert isinstance(departments, list)
    dept_names = [d["department_name"] for d in departments]
    assert "Engineering" in dept_names


def test_dashboard_report_api(client, hr_headers):
    """Test enterprise compliance report endpoint."""
    res = client.get("/api/dashboard/report", headers=hr_headers)
    assert res.status_code == 200
    report = res.get_json()["data"]
    assert "ENTERPRISE DOCUMENT COMPLIANCE REPORT" in report["summary_text"]
    assert "overview" in report


def test_dashboard_csv_export(client, hr_headers):
    """Test compliance CSV export endpoint."""
    res = client.get("/api/dashboard/export-csv", headers=hr_headers)
    assert res.status_code == 200
    assert res.mimetype == "text/csv"
    csv_text = res.data.decode("utf-8")
    assert "Employee ID" in csv_text
    assert "Compliance Score (%)" in csv_text
    assert "EMP_DASH_01" in csv_text
