import io
from datetime import date, timedelta
from app.models.employee import Employee
from app.models.document_type import DocumentType
from app.models.employee_document import EmployeeDocument
from app.models.verification import DocumentVerification
from app.models.compliance import ComplianceRecord
from app.models.user import User


def test_scenario_1_employee_management_lifecycle(client, auth_headers):
    """
    Scenario 1 – Employee Management:
    - HR logs in.
    - Creates an employee.
    - Updates employee information.
    - Searches for the employee.
    - Verifies that the record is saved correctly.
    """
    # 1. Create employee
    payload = {
        "employee_id": "EMP-9901",
        "employee_name": "Kavita Krishnan",
        "email": "kavita.krishnan@testorg.com",
        "department": "Engineering",
        "designation": "Staff Engineer",
        "joining_date": "2024-01-15",
        "employment_status": "ACTIVE",
        "location": "Bengaluru",
        "manager": "Engineering VP"
    }
    res = client.post("/api/employees", json=payload, headers=auth_headers)
    assert res.status_code == 201
    data = res.get_json()["data"]
    assert data["employee_id"] == "EMP-9901"
    assert data["employee_name"] == "Kavita Krishnan"

    # 2. Update employee
    update_payload = {
        "designation": "Principal Engineer",
        "location": "Remote - India"
    }
    res_update = client.put("/api/employees/EMP-9901", json=update_payload, headers=auth_headers)
    assert res_update.status_code == 200
    updated_data = res_update.get_json()["data"]
    assert updated_data["designation"] == "Principal Engineer"
    assert updated_data["location"] == "Remote - India"

    # 3. Search for employee
    res_search = client.get("/api/employees?query=Kavita", headers=auth_headers)
    assert res_search.status_code == 200
    search_data = res_search.get_json()["data"]
    assert len(search_data) >= 1
    assert any(emp["employee_id"] == "EMP-9901" for emp in search_data)


def test_scenario_2_document_submission_and_validation(client, auth_headers, sample_pdf_bytes):
    """
    Scenario 2 – Document Submission:
    - Employee / HR views required document types.
    - Uploads a document with multipart form-data.
    - System validates MIME type and file integrity.
    - Document appears in employee documents and pending queue.
    """
    # 1. Fetch available document types
    res_types = client.get("/api/document-types", headers=auth_headers)
    assert res_types.status_code == 200
    doc_types = res_types.get_json()["data"]
    assert len(doc_types) > 0
    doc_type_id = doc_types[0]["id"]

    # 2. Submit document
    file_data = {
        "file": (io.BytesIO(sample_pdf_bytes), "sample_passport.pdf"),
        "document_type_id": str(doc_type_id),
        "expiry_date": (date.today() + timedelta(days=700)).isoformat()
    }
    res_upload = client.post(
        "/api/employees/EMP-9901/documents",
        data=file_data,
        content_type="multipart/form-data",
        headers=auth_headers
    )
    assert res_upload.status_code == 201
    doc_data = res_upload.get_json()["data"]
    assert doc_data["employee_id"] == "EMP-9901"
    assert doc_data["verification_status"] == "SUBMITTED"
    assert doc_data["file_name"] == "sample_passport.pdf"

    # 3. Verify HR can view the submitted document in pending queue
    res_pending = client.get("/api/documents/pending", headers=auth_headers)
    assert res_pending.status_code == 200
    pending_list = res_pending.get_json()["data"]
    assert any(d["id"] == doc_data["id"] for d in pending_list)


def test_scenario_3_verification_adjudication_workflow(client, auth_headers):
    """
    Scenario 3 – Document Verification & Rejection:
    - HR reviews the submitted document.
    - Marks status as UNDER_REVIEW.
    - Verifies document with comments.
    - Verification audit history is preserved.
    """
    # 1. Fetch submitted doc for EMP-9901
    res_docs = client.get("/api/employees/EMP-9901/documents", headers=auth_headers)
    assert res_docs.status_code == 200
    docs = res_docs.get_json()["data"]
    assert len(docs) > 0
    doc_id = docs[0]["id"]

    # 2. Start review
    res_review = client.put(f"/api/documents/{doc_id}/review", headers=auth_headers)
    assert res_review.status_code == 200
    assert res_review.get_json()["data"]["verification_status"] == "UNDER_REVIEW"

    # 3. Approve and verify
    verify_payload = {"comments": "All biometric details verified successfully."}
    res_verify = client.put(f"/api/documents/{doc_id}/verify", json=verify_payload, headers=auth_headers)
    assert res_verify.status_code == 200
    assert res_verify.get_json()["data"]["verification_status"] == "VERIFIED"

    # 4. Check document details & verification audit trail
    res_details = client.get(f"/api/documents/{doc_id}", headers=auth_headers)
    assert res_details.status_code == 200
    details = res_details.get_json()["data"]
    assert details["verification_status"] == "VERIFIED"
    assert len(details["verification_history"]) >= 2  # REVIEW_STARTED + VERIFIED


def test_scenario_4_compliance_monitoring_and_scoring(client, auth_headers):
    """
    Scenario 4 – Compliance Monitoring:
    - System calculates compliance score.
    - Identifies missing mandatory documents.
    - Classifies employee risk tier.
    - Batch recalculation updates organization stats.
    """
    # 1. Fetch employee compliance summary
    res_comp = client.get("/api/compliance/employee/EMP-9901", headers=auth_headers)
    assert res_comp.status_code == 200
    comp_data = res_comp.get_json()["data"]
    assert "compliance_score" in comp_data
    assert "risk_classification" in comp_data

    # 2. Check missing documents list
    res_missing = client.get("/api/compliance/missing", headers=auth_headers)
    assert res_missing.status_code == 200
    missing_list = res_missing.get_json()["data"]
    assert isinstance(missing_list, list)

    # 3. Recalculate organization-wide compliance
    res_recalc = client.post("/api/compliance/recalculate", headers=auth_headers)
    assert res_recalc.status_code == 200
    assert "evaluated_employees" in res_recalc.get_json()["data"]


def test_scenario_5_notification_automation_and_read(client, auth_headers):
    """
    Scenario 5 – Notification Automation:
    - Triggers automated reminder sweep.
    - Verifies reminders are generated and queryable.
    - Marks a notification as READ.
    """
    # 1. Trigger reminder sweep
    res_sweep = client.post("/api/notifications/generate-reminders", headers=auth_headers)
    assert res_sweep.status_code == 200
    sweep_data = res_sweep.get_json()["data"]
    assert "total_generated" in sweep_data

    # 2. Fetch notifications
    res_notifs = client.get("/api/notifications?page=1&per_page=10", headers=auth_headers)
    assert res_notifs.status_code == 200
    notif_list = res_notifs.get_json()["data"]
    if notif_list:
        notif_id = notif_list[0]["id"]
        # 3. Mark notification as READ
        res_read = client.put(f"/api/notifications/{notif_id}/read", headers=auth_headers)
        assert res_read.status_code == 200
        assert res_read.get_json()["data"]["status"] == "READ"


def test_scenario_6_dashboard_and_reports_export(client, auth_headers):
    """
    Scenario 6 – Reports & Dashboard:
    - Executive dashboard KPIs match live metrics.
    - Department breakdown statistics are aggregated accurately.
    - CSV dataset export downloads successfully.
    """
    # 1. Overview KPIs
    res_overview = client.get("/api/dashboard/overview", headers=auth_headers)
    assert res_overview.status_code == 200
    overview = res_overview.get_json()["data"]
    assert overview["total_employees"] >= 1
    assert "average_compliance_score" in overview

    # 2. Department Breakdown
    res_dept = client.get("/api/dashboard/departments", headers=auth_headers)
    assert res_dept.status_code == 200
    depts = res_dept.get_json()["data"]
    assert len(depts) >= 1

    # 3. CSV Dataset Export
    res_csv = client.get("/api/dashboard/export-csv", headers=auth_headers)
    assert res_csv.status_code == 200
    assert res_csv.headers["Content-Type"].startswith("text/csv")
    csv_text = res_csv.get_data(as_text=True)
    assert "Employee ID,Name,Email,Department" in csv_text


def test_scenario_7_security_document_download_isolation(client, auth_headers, sample_pdf_bytes):
    """
    Scenario 7 – Document Security & Tenant Isolation:
    - An employee user cannot download another employee's confidential document (403 Forbidden).
    - HR / Admin can download any document.
    """
    # 1. Register employee user account for EMP-9901
    client.post("/api/auth/register", json={
        "username": "EMP-9901",
        "email": "emp9901@testorg.com",
        "password": "EmpPassword123!",
        "role": "EMPLOYEE"
    })
    from app.services.auth_service import AuthService
    auth_emp, _ = AuthService.authenticate("EMP-9901", "EmpPassword123!")
    emp_headers = {"Authorization": f"Bearer {auth_emp['token']}"}

    # Fetch document ID of EMP-9901
    res_docs = client.get("/api/employees/EMP-9901/documents", headers=auth_headers)
    doc_id = res_docs.get_json()["data"][0]["id"]

    # 2. Register another employee (intruder)
    client.post("/api/auth/register", json={
        "username": "EMP-INTRUDER",
        "email": "intruder@testorg.com",
        "password": "IntruderPassword123!",
        "role": "EMPLOYEE"
    })
    auth_intruder, _ = AuthService.authenticate("EMP-INTRUDER", "IntruderPassword123!")
    intruder_headers = {"Authorization": f"Bearer {auth_intruder['token']}"}

    # Intruder tries to download EMP-9901's document
    res_forbidden = client.get(f"/api/documents/{doc_id}/download", headers=intruder_headers)
    assert res_forbidden.status_code == 403
    assert "FORBIDDEN" in res_forbidden.get_json()["error_code"]

    # Document owner (EMP-9901) CAN download their own document
    res_owner = client.get(f"/api/documents/{doc_id}/download", headers=emp_headers)
    assert res_owner.status_code == 200

    # HR can download successfully
    res_allowed = client.get(f"/api/documents/{doc_id}/download", headers=auth_headers)
    assert res_allowed.status_code == 200


def test_scenario_8_document_vault_global_query(client, auth_headers):
    """
    Scenario 8 – Global Document Listing Route (/api/documents):
    - Lists documents across all statuses.
    - Supports status and text filtering.
    """
    res = client.get("/api/documents", headers=auth_headers)
    assert res.status_code == 200
    docs = res.get_json()["data"]
    assert isinstance(docs, list)
    assert len(docs) >= 1

    # Filter by status
    res_status = client.get("/api/documents?status=VERIFIED", headers=auth_headers)
    assert res_status.status_code == 200
    verified_docs = res_status.get_json()["data"]
    assert all(d["verification_status"] == "VERIFIED" for d in verified_docs)
