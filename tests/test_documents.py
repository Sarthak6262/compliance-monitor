import io
import pytest
from app.services.employee_service import EmployeeService


@pytest.fixture(autouse=True)
def ensure_emp101(app):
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


def test_submit_valid_document(client, hr_headers, hr_token):
    """Test successful document upload with valid PDF header and metadata."""
    # Find PAN document type id
    types_res = client.get("/api/document-types", headers=hr_headers)
    pan_type = next(t for t in types_res.get_json()["data"] if t["document_name"] == "PAN")

    pdf_content = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    data = {
        "document_type_id": str(pan_type["id"]),
        "file": (io.BytesIO(pdf_content), "pan_card.pdf")
    }

    response = client.post(
        "/api/employees/EMP101/documents",
        data=data,
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {hr_token}"}
    )
    assert response.status_code == 201
    doc_data = response.get_json()["data"]
    assert doc_data["file_name"] == "pan_card.pdf"
    assert doc_data["file_extension"] == "PDF"
    assert doc_data["verification_status"] == "SUBMITTED"
    assert doc_data["version"] == 1


def test_submit_invalid_extension(client, hr_token):
    """Test upload rejection for disallowed file extensions (e.g. .exe)."""
    response = client.post(
        "/api/employees/EMP101/documents",
        data={
            "document_type_id": "1",
            "file": (io.BytesIO(b"binary content"), "payload.exe")
        },
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {hr_token}"}
    )
    assert response.status_code == 400
    assert "not supported" in response.get_json()["message"].lower()


def test_submit_content_mismatch_fake_pdf(client, hr_token):
    """Test security rejection when magic bytes do not match declared extension."""
    response = client.post(
        "/api/employees/EMP101/documents",
        data={
            "document_type_id": "1",
            "file": (io.BytesIO(b"This is plain text pretending to be PDF"), "fake.pdf")
        },
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {hr_token}"}
    )
    assert response.status_code == 400
    assert "content does not match" in response.get_json()["message"].lower()


def test_prevent_duplicate_pending_submission(client, hr_headers, hr_token):
    """Test that submitting the same document type while one is already pending is rejected."""
    types_res = client.get("/api/document-types", headers=hr_headers)
    pan_type = next(t for t in types_res.get_json()["data"] if t["document_name"] == "PAN")

    pdf_content = b"%PDF-1.4\nDuplicate test"
    data = {
        "document_type_id": str(pan_type["id"]),
        "file": (io.BytesIO(pdf_content), "pan_copy.pdf")
    }

    response = client.post(
        "/api/employees/EMP101/documents",
        data=data,
        content_type="multipart/form-data",
        headers={"Authorization": f"Bearer {hr_token}"}
    )
    assert response.status_code == 400
    assert "pending verification" in response.get_json()["message"].lower()


def test_get_employee_documents_and_download(client, hr_headers, hr_token):
    """Test retrieving employee documents and downloading the file."""
    res = client.get("/api/employees/EMP101/documents", headers=hr_headers)
    assert res.status_code == 200
    docs = res.get_json()["data"]
    assert len(docs) >= 1
    doc_id = docs[0]["id"]

    # Download document
    dl_res = client.get(f"/api/documents/{doc_id}/download", headers=hr_headers)
    assert dl_res.status_code == 200
    assert dl_res.data.startswith(b"%PDF-1.4")
