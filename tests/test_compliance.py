from datetime import date, timedelta
from app.services.compliance_service import ComplianceService
from app.services.employee_service import EmployeeService
from app.models.employee_document import EmployeeDocument
from app.extensions import db


def ensure_test_employee(emp_id="EMP_COMP_01", department="Engineering"):
    emp = EmployeeService.get_employee(emp_id)
    if not emp:
        EmployeeService.create_employee({
            "employee_id": emp_id,
            "employee_name": "Compliance Test Employee",
            "email": f"{emp_id.lower()}@test.com",
            "department": department,
            "designation": "Software Engineer",
            "joining_date": "2025-01-01",
            "employment_status": "ACTIVE"
        })
    return emp_id


def test_compliance_calculation_and_missing_docs(app):
    """Test compliance calculation identifying missing documents and calculating score."""
    with app.app_context():
        emp_id = ensure_test_employee("EMP_COMP_01")
        record, err = ComplianceService.calculate_employee_compliance(emp_id)
        assert err is None
        assert record is not None
        assert record.total_mandatory_docs > 0
        assert record.missing_docs_count > 0
        assert record.compliance_score == 0.0 or record.compliance_score < 70.0
        assert record.risk_classification == "High Risk"
        assert len(record.non_compliance_reasons) > 0


def test_expired_document_detection(app):
    """Test that documents past their expiry date are detected and marked EXPIRED."""
    with app.app_context():
        emp_id = ensure_test_employee("EMP_COMP_02")
        # Create an expired document for EMP_COMP_02
        doc = EmployeeDocument(
            employee_id=emp_id,
            document_type_id=1,
            file_name="old_doc.pdf",
            file_path=f"{emp_id}/old_doc.pdf",
            file_extension="PDF",
            file_size=5000,
            expiry_date=date.today() - timedelta(days=10),
            verification_status="VERIFIED",
            is_active=True
        )
        db.session.add(doc)
        db.session.commit()

        # Recalculate compliance
        record, _ = ComplianceService.calculate_employee_compliance(emp_id)
        assert doc.verification_status == "EXPIRED"
        assert record.expired_docs_count >= 1


def test_expiring_soon_detection(app):
    """Test detection of documents expiring within 30 days."""
    with app.app_context():
        emp_id = ensure_test_employee("EMP_COMP_03")
        # Create a document expiring in 15 days
        doc = EmployeeDocument(
            employee_id=emp_id,
            document_type_id=2,
            file_name="expiring_doc.pdf",
            file_path=f"{emp_id}/expiring_doc.pdf",
            file_extension="PDF",
            file_size=5000,
            expiry_date=date.today() + timedelta(days=15),
            verification_status="VERIFIED",
            is_active=True
        )
        db.session.add(doc)
        db.session.commit()

        record, _ = ComplianceService.calculate_employee_compliance(emp_id)
        assert record.expiring_docs_count >= 1


def test_compliance_api_endpoints(client, hr_headers):
    """Test compliance summary and employee compliance REST APIs."""
    ensure_test_employee("EMP_COMP_01")
    # Summary
    sum_res = client.get("/api/compliance/summary", headers=hr_headers)
    assert sum_res.status_code == 200
    summary = sum_res.get_json()["data"]
    assert "total_employees" in summary
    assert "high_risk" in summary

    # Individual
    emp_res = client.get("/api/compliance/employee/EMP_COMP_01", headers=hr_headers)
    assert emp_res.status_code == 200
    emp_comp = emp_res.get_json()["data"]
    assert "compliance_score" in emp_comp
    assert "risk_classification" in emp_comp

