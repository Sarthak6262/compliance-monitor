from datetime import date, datetime, timezone, timedelta
from flask import current_app
from app.extensions import db
from app.models.employee import Employee
from app.models.document_type import DocumentType
from app.models.employee_document import EmployeeDocument
from app.models.compliance import ComplianceRecord
from app.repositories.database_repository import (
    EmployeeRepository,
    DocumentTypeRepository,
    DocumentRepository,
    ComplianceRepository,
    AuditLogRepository
)
from app.utils.logger import get_compliance_logger


class ComplianceService:
    """Core Compliance Validation and Scoring Engine."""

    @staticmethod
    def calculate_employee_compliance(employee_id, as_of_date=None, auto_commit=True):
        """
        Evaluate full compliance for an individual employee:
        1. Identifies missing mandatory documents.
        2. Detects expired documents and marks them EXPIRED.
        3. Identifies documents expiring within threshold.
        4. Identifies rejected documents.
        5. Computes compliance score and risk classification.
        6. Persists/updates ComplianceRecord.
        """
        logger = get_compliance_logger()
        if as_of_date is None:
            as_of_date = date.today()

        emp = EmployeeRepository.get_by_id(employee_id)
        if not emp:
            return None, f"Employee with ID '{employee_id}' not found."

        # 1. Fetch applicable mandatory document types
        mandatory_types = DocumentTypeRepository.get_mandatory_types()
        applicable_mandatory_types = [
            dt for dt in mandatory_types
            if dt.applicable_to == "ALL" or dt.applicable_to.upper() == emp.employment_status.upper()
        ]
        total_mandatory = len(applicable_mandatory_types)

        # 2. Fetch employee's active documents
        active_docs = EmployeeDocument.query.filter_by(
            employee_id=emp.employee_id,
            is_active=True
        ).all()

        docs_by_type = {doc.document_type_id: doc for doc in active_docs}

        # 3. Check Expirations & Status Updates
        expired_count = 0
        expiring_count = 0
        warning_days = current_app.config.get("EXPIRY_WARNING_DAYS", 30)

        for doc in active_docs:
            if doc.expiry_date:
                days_until_expiry = (doc.expiry_date - as_of_date).days
                if days_until_expiry < 0:
                    expired_count += 1
                    if doc.verification_status != "EXPIRED":
                        doc.verification_status = "EXPIRED"
                        logger.info(
                            f"Marked document {doc.id} ({doc.file_name}) of employee {emp.employee_id} as EXPIRED (Expired on {doc.expiry_date})"
                        )
                elif 0 <= days_until_expiry <= warning_days:
                    expiring_count += 1

        # 4. Evaluate Mandatory Documents & Missing List
        verified_mandatory = 0
        missing_docs = []
        reasons = []

        for req_type in applicable_mandatory_types:
            submitted_doc = docs_by_type.get(req_type.id)
            if not submitted_doc:
                missing_docs.append(req_type.document_name)
                reasons.append(f"Missing mandatory document: {req_type.document_name}")
            elif submitted_doc.verification_status == "VERIFIED":
                verified_mandatory += 1
            elif submitted_doc.verification_status == "EXPIRED":
                reasons.append(f"Mandatory document expired: {req_type.document_name}")
            elif submitted_doc.verification_status == "REJECTED":
                reasons.append(f"Mandatory document rejected: {req_type.document_name}")
            elif submitted_doc.verification_status in ("SUBMITTED", "UNDER_REVIEW"):
                reasons.append(f"Mandatory document pending verification: {req_type.document_name}")

        # 5. Rejected documents check across all active documents
        rejected_count = sum(1 for doc in active_docs if doc.verification_status == "REJECTED")

        # 6. Calculate Score
        if total_mandatory == 0:
            compliance_score = 100.0
        else:
            compliance_score = (verified_mandatory / total_mandatory) * 100.0
        compliance_score = round(compliance_score, 2)

        # 7. Classification
        high_risk_threshold = current_app.config.get("COMPLIANCE_HIGH_RISK_THRESHOLD", 70.0)
        fully_compliant_threshold = current_app.config.get("COMPLIANCE_FULLY_COMPLIANT_THRESHOLD", 90.0)

        if compliance_score >= fully_compliant_threshold:
            classification = "Fully Compliant"
        elif compliance_score >= high_risk_threshold:
            classification = "Partially Compliant"
        else:
            classification = "High Risk"

        # 8. Save or update ComplianceRecord
        record = ComplianceRepository.get_by_employee_id(emp.employee_id)
        if not record:
            record = ComplianceRecord(employee_id=emp.employee_id)
            db.session.add(record)

        record.compliance_score = compliance_score
        record.risk_classification = classification
        record.total_mandatory_docs = total_mandatory
        record.verified_mandatory_docs = verified_mandatory
        record.missing_docs_count = len(missing_docs)
        record.expired_docs_count = expired_count
        record.expiring_docs_count = expiring_count
        record.rejected_docs_count = rejected_count
        record.non_compliance_reasons = reasons
        record.last_calculated_at = datetime.now(timezone.utc)

        if auto_commit:
            db.session.commit()

        logger.info(
            f"Compliance calculated for {emp.employee_id}: score={compliance_score}%, class={classification}, missing={len(missing_docs)}"
        )

        return record, None

    @staticmethod
    def recalculate_all_employees(as_of_date=None):
        """
        Batch recalculation for all active employees.
        Returns summary count of evaluated employees.
        """
        employees = EmployeeRepository.get_all_active()
        results = []
        for emp in employees:
            record, _ = ComplianceService.calculate_employee_compliance(
                emp.employee_id, as_of_date=as_of_date, auto_commit=False
            )
            if record:
                results.append(record)
        db.session.commit()
        return len(results)

    @staticmethod
    def get_compliance_summary():
        """
        Aggregate compliance metrics across the organization.
        """
        records = ComplianceRepository.get_all_records()
        total_employees = len(records)
        fully_compliant = sum(1 for r in records if r.risk_classification == "Fully Compliant")
        partially_compliant = sum(1 for r in records if r.risk_classification == "Partially Compliant")
        high_risk = sum(1 for r in records if r.risk_classification == "High Risk")
        total_missing = sum(r.missing_docs_count for r in records)
        total_expired = sum(r.expired_docs_count for r in records)
        total_expiring = sum(r.expiring_docs_count for r in records)

        pending_docs_count = DocumentRepository.get_pending_verification()

        return {
            "total_employees": total_employees,
            "fully_compliant": fully_compliant,
            "partially_compliant": partially_compliant,
            "high_risk": high_risk,
            "missing_documents": total_missing,
            "expired_documents": total_expired,
            "expiring_soon_documents": total_expiring,
            "pending_verification": len(pending_docs_count)
        }

    @staticmethod
    def get_employees_with_expired_documents():
        """Retrieve all employees who currently have expired documents."""
        records = ComplianceRecord.query.filter(ComplianceRecord.expired_docs_count > 0).all()
        result = []
        for r in records:
            emp = EmployeeRepository.get_by_id(r.employee_id)
            if emp:
                expired_docs = [
                    d.to_dict() for d in DocumentRepository.get_employee_documents(emp.employee_id)
                    if d.verification_status == "EXPIRED"
                ]
                result.append({
                    "employee": emp.to_dict(),
                    "compliance_score": r.compliance_score,
                    "expired_documents": expired_docs
                })
        return result

    @staticmethod
    def get_employees_with_expiring_documents(window_days=30):
        """Retrieve employees with documents expiring within window_days."""
        expiring_docs = DocumentRepository.get_expiring_documents(window_days=window_days)
        emp_ids = {d.employee_id for d in expiring_docs}
        result = []
        for emp_id in emp_ids:
            emp = EmployeeRepository.get_by_id(emp_id)
            if emp:
                docs = [d.to_dict() for d in expiring_docs if d.employee_id == emp_id]
                record = ComplianceRepository.get_by_employee_id(emp_id)
                result.append({
                    "employee": emp.to_dict(),
                    "compliance_score": record.compliance_score if record else 0.0,
                    "expiring_documents": docs
                })
        return result

    @staticmethod
    def get_employees_with_missing_documents(department=None):
        """Retrieve employees who have missing mandatory documents."""
        stmt = ComplianceRecord.query.filter(ComplianceRecord.missing_docs_count > 0)
        records = stmt.all()
        result = []
        for r in records:
            emp = EmployeeRepository.get_by_id(r.employee_id)
            if emp:
                if department and emp.department.lower() != department.strip().lower():
                    continue
                result.append({
                    "employee": emp.to_dict(),
                    "compliance_score": r.compliance_score,
                    "missing_documents_count": r.missing_docs_count,
                    "reasons": r.non_compliance_reasons
                })
        return result
