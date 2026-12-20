import io
import pytest
from app.utils.validators import (
    validate_email,
    validate_employee_id,
    validate_date,
    validate_required_fields,
    validate_pagination_params
)
from app.utils.file_handler import (
    is_allowed_extension,
    validate_file_content,
    ensure_employee_directory,
    FileValidationError
)


def test_app_creation(app):
    """Test that application initializes with testing configuration."""
    assert app is not None
    assert app.config["TESTING"] is True
    assert app.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"


def test_healthcheck_endpoint(client):
    """Test that /api/health returns standardized JSON with healthy status."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()

    assert data["success"] is True
    assert "data" in data
    assert data["data"]["status"] == "healthy"
    assert "environment" in data["data"]
    assert "timestamp" in data["data"]


def test_not_found_standard_error(client):
    """Test that a 404 response returns standard error envelope."""
    response = client.get("/api/non-existent-route")
    assert response.status_code == 404
    data = response.get_json()

    assert data["success"] is False
    assert data["error_code"] == "NOT_FOUND"
    assert "not found" in data["message"].lower()


def test_validators():
    """Verify core input validation logic."""
    # Email
    assert validate_email("john.doe@enterprise.com") is True
    assert validate_email("invalid-email") is False
    assert validate_email("") is False

    # Employee ID
    assert validate_employee_id("EMP10001") is True
    assert validate_employee_id("E-1234") is True
    assert validate_employee_id("AB") is False  # too short
    assert validate_employee_id("") is False

    # Dates
    valid, res = validate_date("2026-05-15")
    assert valid is True
    assert str(res) == "2026-05-15"

    invalid, err = validate_date("15/05/2026")
    assert invalid is False
    assert "YYYY-MM-DD" in err

    # Required fields
    valid_req, missing = validate_required_fields({"name": "Test", "role": "Dev"}, ["name", "role"])
    assert valid_req is True
    assert len(missing) == 0

    invalid_req, missing = validate_required_fields({"name": "Test"}, ["name", "email"])
    assert invalid_req is False
    assert "email" in missing

    # Pagination
    page, per_page = validate_pagination_params("2", "50")
    assert page == 2
    assert per_page == 50

    page_def, per_page_def = validate_pagination_params("-1", "500")
    assert page_def == 1
    assert per_page_def == 100  # Max limit enforced


def test_file_handler_security(app):
    """Verify file security validation and path traversal prevention."""
    # Allowed extensions
    assert is_allowed_extension("resume.pdf") is True
    assert is_allowed_extension("photo.PNG") is True
    assert is_allowed_extension("script.sh") is False
    assert is_allowed_extension("payload.exe") is False

    # Content signature inspection
    pdf_stream = io.BytesIO(b"%PDF-1.4 valid test pdf content")
    assert validate_file_content(pdf_stream, "pdf") is True

    fake_pdf_stream = io.BytesIO(b"MZ this is an executable disguised as pdf")
    assert validate_file_content(fake_pdf_stream, "pdf") is False

    # Directory traversal prevention
    upload_root = app.config["UPLOAD_FOLDER"]
    safe_dir = ensure_employee_directory(upload_root, "EMP10001")
    assert safe_dir.exists()

    with pytest.raises(FileValidationError):
        ensure_employee_directory(upload_root, "")


def test_custom_domain_exceptions(client, app):
    """Verify custom enterprise domain exceptions handle error codes and statuses."""
    from app.utils.exceptions import (
        EmployeeNotFoundError,
        DocumentNotFoundError,
        DuplicateDocumentError,
        ExpiredDocumentError,
        UnauthorizedActionError,
        ComplianceCalculationError
    )

    err = EmployeeNotFoundError("EMP-999 not found")
    assert err.status_code == 404
    assert err.error_code == "EMPLOYEE_NOT_FOUND"

    dup = DuplicateDocumentError("Document already submitted")
    assert dup.status_code == 409
    assert dup.error_code == "DUPLICATE_DOCUMENT"

    exp = ExpiredDocumentError("Document has expired")
    assert exp.status_code == 400
    assert exp.error_code == "DOCUMENT_EXPIRED"


def test_email_service_dispatch(app):
    """Verify email integration service handles simulated and template email delivery."""
    from app.services.email_service import EmailService
    with app.app_context():
        # Test simulated sending (EMAIL_ENABLED=False in test)
        success, msg = EmailService.send_email(
            to_email="test.emp@enterprise.com",
            subject="Compliance Notice",
            body_text="Please submit your mandatory documents."
        )
        assert success is True
        assert "Simulated email" in msg or "delivered" in msg
