from datetime import date, datetime, timezone
import pytest
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models.employee import Employee
from app.models.document_type import DocumentType
from app.models.employee_document import EmployeeDocument
from app.models.verification import DocumentVerification
from app.models.compliance import ComplianceRecord
from app.models.notification import Notification
from app.models.audit_log import AuditLog
from app.models.user import User
from app.repositories.database_repository import (
    EmployeeRepository,
    DocumentTypeRepository,
    DocumentRepository,
    ComplianceRepository,
    NotificationRepository,
    AuditLogRepository,
    UserRepository
)


def test_employee_crud_and_uniqueness(app):
    """Test employee creation, querying, and unique constraints."""
    with app.app_context():
        # Create
        emp = Employee(
            employee_id="EMP001",
            employee_name="Alice Smith",
            email="alice@company.com",
            department="Engineering",
            designation="Senior Engineer",
            joining_date=date(2025, 1, 10),
            employment_status="ACTIVE",
            location="New York",
            manager="Bob Manager"
        )
        db.session.add(emp)
        db.session.commit()

        # Query
        fetched = EmployeeRepository.get_by_id("EMP001")
        assert fetched is not None
        assert fetched.employee_name == "Alice Smith"
        assert fetched.to_dict()["department"] == "Engineering"

        # Duplicate Employee ID check
        dup_emp = Employee(
            employee_id="EMP001",
            employee_name="Duplicate Alice",
            email="another@company.com",
            department="Product",
            designation="PM",
            joining_date=date(2025, 2, 1)
        )
        db.session.add(dup_emp)
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()


def test_document_type_and_documents(app):
    """Test document type and employee document relations."""
    with app.app_context():
        doc_type = DocumentType(
            document_name="Passport",
            mandatory=True,
            validity_period=3650,
            applicable_to="ALL"
        )
        db.session.add(doc_type)
        db.session.commit()

        assert doc_type.id is not None
        assert doc_type.mandatory is True

        # Attach document to employee
        emp = EmployeeRepository.get_by_id("EMP001")
        doc = EmployeeDocument(
            employee_id=emp.employee_id,
            document_type_id=doc_type.id,
            file_name="passport_scan.pdf",
            file_path="EMP001/uuid123.pdf",
            file_extension="PDF",
            file_size=102450,
            verification_status="SUBMITTED"
        )
        db.session.add(doc)
        db.session.commit()

        assert doc.id is not None
        assert doc.employee.employee_id == "EMP001"
        assert doc.document_type.document_name == "Passport"
        doc_dict = doc.to_dict()
        assert doc_dict["file_name"] == "passport_scan.pdf"
        assert "uuid123.pdf" not in doc_dict["file_name"]
        assert "C:" not in str(doc_dict)  # Ensure no host paths exposed


def test_verification_history(app):
    """Test document verification recording."""
    with app.app_context():
        doc = EmployeeDocument.query.first()
        assert doc is not None

        verification = DocumentVerification(
            document_id=doc.id,
            action="VERIFIED",
            reviewer_id="hr_officer",
            reviewer_role="HR",
            comments="All details validated against identity database."
        )
        db.session.add(verification)
        doc.verification_status = "VERIFIED"
        db.session.commit()

        history = doc.verifications.all()
        assert len(history) == 1
        assert history[0].action == "VERIFIED"
        assert history[0].reviewer_id == "hr_officer"


def test_compliance_record_json_reasons(app):
    """Test compliance record calculation and JSON reasons handling."""
    with app.app_context():
        reasons = ["Address proof is missing", "Background verification is pending"]
        record = ComplianceRecord(
            employee_id="EMP001",
            compliance_score=85.0,
            risk_classification="Partially Compliant",
            total_mandatory_docs=5,
            verified_mandatory_docs=4,
            missing_docs_count=1,
            non_compliance_reasons=reasons
        )
        db.session.add(record)
        db.session.commit()

        fetched = ComplianceRepository.get_by_employee_id("EMP001")
        assert fetched.compliance_score == 85.0
        assert fetched.non_compliance_reasons == reasons


def test_user_authentication_model(app):
    """Test password hashing and verification on User model."""
    with app.app_context():
        user = User(
            username="test_admin",
            email="admin_test@company.com",
            role="ADMIN"
        )
        user.set_password("SecurePassword456!")
        db.session.add(user)
        db.session.commit()

        assert user.password_hash != "SecurePassword456!"
        assert user.check_password("SecurePassword456!") is True
        assert user.check_password("WrongPassword") is False
