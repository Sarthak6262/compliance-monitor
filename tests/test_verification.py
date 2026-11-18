import io
import pytest
from app.services.employee_service import EmployeeService


@pytest.fixture(autouse=True)
def ensure_emp_for_verification(app):
    with app.app_context():
        if not EmployeeService.get_employee("EMP101"):
            EmployeeService.create_employee({
                "employee_id": "EMP101",
                "employee_name": "Rajesh Kumar",
                "email": "rajesh.kumar@enterprise.com",
                "department": "Engineering",
                "designation": "Staff Engineer",
                "joining_date": "2025-03-01",
                "employment_status": "ACTIVE"
            })


def test_verification_workflow(client, hr_headers, hr_token):
    """Test full document verification workflow: SUBMITTED -> UNDER_REVIEW -> VERIFIED."""
    # Ensure there is a pending document
    types_res = client.get("/api/document-types", headers=hr_headers)
    pan_type = next(t for t in types_res.get_json()["data"] if t["document_name"] == "Bank Proof")

    pdf_content = b"%PDF-1.4\nBank proof verification test file"
    upload_res = client.post(
        "/api/employees/EMP101/documents",
        data={
            "document_type_id": str(pan_type["id"]),
            "file": (io.BytesIO(pdf_content), "bank_proof.pdf")
        },
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {hr_token}"}
    )
    assert upload_res.status_code == 201
    doc_id = upload_res.get_json()["data"]["id"]

    # 1. Fetch pending document
    res = client.get("/api/documents/pending", headers=hr_headers)
    assert res.status_code == 200
    pending_list = res.get_json()["data"]
    assert any(d["id"] == doc_id for d in pending_list)

    # 2. Start Review
    review_res = client.put(f"/api/documents/{doc_id}/review", headers=hr_headers)
    assert review_res.status_code == 200
    assert review_res.get_json()["data"]["verification_status"] == "UNDER_REVIEW"

    # 3. Verify & Approve
    verify_res = client.put(f"/api/documents/{doc_id}/verify", json={
        "comments": "Bank proof verified against cancelled cheque successfully."
    }, headers=hr_headers)
    assert verify_res.status_code == 200
    verified_data = verify_res.get_json()["data"]
    assert verified_data["verification_status"] == "VERIFIED"

    # 4. Check details & verification history
    detail_res = client.get(f"/api/documents/{doc_id}", headers=hr_headers)
    history = detail_res.get_json()["data"]["verification_history"]
    actions = [h["action"] for h in history]
    assert "REVIEW_STARTED" in actions
    assert "VERIFIED" in actions



def test_rejection_workflow(client, hr_headers, hr_token):
    """Test document rejection with mandatory reason and resubmission."""
    # Find Aadhaar type
    types_res = client.get("/api/document-types", headers=hr_headers)
    aadhaar_type = next(t for t in types_res.get_json()["data"] if "Aadhaar" in t["document_name"])

    # Upload Aadhaar
    pdf_content = b"%PDF-1.4\nAadhaar test file"
    upload_res = client.post(
        "/api/employees/EMP101/documents",
        data={
            "document_type_id": str(aadhaar_type["id"]),
            "file": (io.BytesIO(pdf_content), "aadhaar.pdf")
        },
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {hr_token}"}
    )
    doc_id = upload_res.get_json()["data"]["id"]

    # Rejection without reason must fail
    fail_res = client.put(f"/api/documents/{doc_id}/reject", json={}, headers=hr_headers)
    assert fail_res.status_code == 400
    assert "rejection_reason" in fail_res.get_json()["message"].lower()

    # Successful rejection with reason
    reject_res = client.put(f"/api/documents/{doc_id}/reject", json={
        "rejection_reason": "Image is blurry; QR code not scannable."
    }, headers=hr_headers)
    assert reject_res.status_code == 200
    assert reject_res.get_json()["data"]["verification_status"] == "REJECTED"

    # Check notification was generated for employee
    notif_res = client.get("/api/notifications?employee_id=EMP101", headers=hr_headers)
    notifs = notif_res.get_json()["data"]
    assert any("rejected" in n["title"].lower() for n in notifs)
