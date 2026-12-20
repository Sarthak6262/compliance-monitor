import io
import pandas as pd
from sqlalchemy import func, case
from app.extensions import db
from app.models.employee import Employee
from app.models.compliance import ComplianceRecord
from app.models.employee_document import EmployeeDocument
from app.repositories.database_repository import (
    EmployeeRepository,
    ComplianceRepository,
    DocumentRepository
)


class ReportService:
    """Service for HR Dashboards, Aggregation Metrics, and Compliance Reports."""

    @staticmethod
    def get_dashboard_overview():
        """
        Aggregate organization-wide metrics using SQL expressions where possible.
        """
        total_employees = db.session.query(func.count(Employee.id)).filter(
            Employee.employment_status == "ACTIVE"
        ).scalar() or 0

        # Compliance record aggregates
        compliance_stats = db.session.query(
            func.count(case((ComplianceRecord.risk_classification == "Fully Compliant", 1))).label("fully_compliant"),
            func.count(case((ComplianceRecord.risk_classification == "Partially Compliant", 1))).label("partially_compliant"),
            func.count(case((ComplianceRecord.risk_classification == "High Risk", 1))).label("high_risk"),
            func.coalesce(func.sum(ComplianceRecord.missing_docs_count), 0).label("missing_docs"),
            func.coalesce(func.sum(ComplianceRecord.expired_docs_count), 0).label("expired_docs"),
            func.coalesce(func.sum(ComplianceRecord.expiring_docs_count), 0).label("expiring_docs"),
            func.coalesce(func.avg(ComplianceRecord.compliance_score), 0.0).label("avg_score")
        ).first()

        pending_verification_count = db.session.query(func.count(EmployeeDocument.id)).filter(
            EmployeeDocument.is_active.is_(True),
            EmployeeDocument.verification_status.in_(["SUBMITTED", "UNDER_REVIEW"])
        ).scalar() or 0

        return {
            "total_employees": total_employees,
            "fully_compliant_employees": compliance_stats.fully_compliant or 0,
            "partially_compliant_employees": compliance_stats.partially_compliant or 0,
            "high_risk_employees": compliance_stats.high_risk or 0,
            "average_compliance_score": round(float(compliance_stats.avg_score or 0.0), 2),
            "missing_documents": int(compliance_stats.missing_docs or 0),
            "expired_documents": int(compliance_stats.expired_docs or 0),
            "expiring_documents": int(compliance_stats.expiring_docs or 0),
            "pending_verification": pending_verification_count
        }

    @staticmethod
    def get_department_statistics():
        """
        Compute compliance statistics grouped by department using SQL aggregations.
        """
        # Join Employee with ComplianceRecord
        rows = db.session.query(
            Employee.department,
            func.count(Employee.id).label("total_employees"),
            func.count(case((ComplianceRecord.risk_classification == "Fully Compliant", 1))).label("compliant_employees"),
            func.count(case((ComplianceRecord.risk_classification != "Fully Compliant", 1))).label("non_compliant_employees"),
            func.coalesce(func.avg(ComplianceRecord.compliance_score), 0.0).label("avg_compliance_score"),
            func.coalesce(func.sum(ComplianceRecord.missing_docs_count), 0).label("total_missing_docs")
        ).outerjoin(
            ComplianceRecord, Employee.employee_id == ComplianceRecord.employee_id
        ).filter(
            Employee.employment_status == "ACTIVE"
        ).group_by(
            Employee.department
        ).order_by(
            Employee.department.asc()
        ).all()

        results = []
        for r in rows:
            results.append({
                "department_name": r.department,
                "total_employees": r.total_employees,
                "compliant_employees": r.compliant_employees,
                "non_compliant_employees": r.non_compliant_employees,
                "average_compliance_score": round(float(r.avg_compliance_score), 2),
                "total_missing_documents": int(r.total_missing_docs)
            })

        return results

    @staticmethod
    def generate_organization_compliance_report():
        """Generate structured organization-level compliance report."""
        overview = ReportService.get_dashboard_overview()
        dept_stats = ReportService.get_department_statistics()

        report_text = f"""
=============================================================
ENTERPRISE DOCUMENT COMPLIANCE REPORT
=============================================================
Total Active Employees       : {overview['total_employees']}
Average Compliance Score     : {overview['average_compliance_score']}%

Compliance Breakdown:
- Fully Compliant            : {overview['fully_compliant_employees']}
- Partially Compliant        : {overview['partially_compliant_employees']}
- High Risk                  : {overview['high_risk_employees']}

Document Status:
- Missing Documents          : {overview['missing_documents']}
- Expired Documents          : {overview['expired_documents']}
- Expiring < 30 Days         : {overview['expiring_documents']}
- Pending HR Verification    : {overview['pending_verification']}
=============================================================
"""
        return {
            "summary_text": report_text.strip(),
            "overview": overview,
            "department_breakdown": dept_stats
        }

    @staticmethod
    def export_compliance_csv():
        """Export employee compliance records to CSV using pandas."""
        records = db.session.query(
            Employee.employee_id,
            Employee.employee_name,
            Employee.email,
            Employee.department,
            Employee.designation,
            Employee.employment_status,
            ComplianceRecord.compliance_score,
            ComplianceRecord.risk_classification,
            ComplianceRecord.missing_docs_count,
            ComplianceRecord.expired_docs_count,
            ComplianceRecord.expiring_docs_count,
            ComplianceRecord.last_calculated_at
        ).outerjoin(
            ComplianceRecord, Employee.employee_id == ComplianceRecord.employee_id
        ).all()

        data = []
        for r in records:
            # Determine Action Required based on compliance state
            if (r.missing_docs_count or 0) > 0:
                action_required = f"Submit {r.missing_docs_count} missing mandatory document(s)"
            elif (r.expired_docs_count or 0) > 0:
                action_required = f"Renew {r.expired_docs_count} expired document(s)"
            elif (r.expiring_docs_count or 0) > 0:
                action_required = f"Renew {r.expiring_docs_count} document(s) expiring within 30 days"
            elif r.compliance_score is not None and r.compliance_score < 100.0:
                action_required = "Await HR verification of submitted documents"
            else:
                action_required = "None - Fully Compliant"

            data.append({
                "Employee ID": r.employee_id,
                "Name": r.employee_name,
                "Email": r.email,
                "Department": r.department,
                "Designation": r.designation,
                "Employment Status": r.employment_status,
                "Compliance Score (%)": round(r.compliance_score, 2) if r.compliance_score is not None else 0.0,
                "Risk Classification": r.risk_classification or "Not Calculated",
                "Missing Documents": r.missing_docs_count or 0,
                "Expired Documents": r.expired_docs_count or 0,
                "Expiring Soon Documents": r.expiring_docs_count or 0,
                "Action Required": action_required,
                "Last Evaluated": r.last_calculated_at.isoformat() if r.last_calculated_at else None
            })

        df = pd.DataFrame(data)
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        return csv_buffer.getvalue()
