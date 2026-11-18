from flask import Blueprint, request
from app.services.compliance_service import ComplianceService
from app.services.auth_service import token_required, roles_required
from app.utils.response_handler import success_response, error_response
from app.repositories.database_repository import ComplianceRepository

compliance_bp = Blueprint("compliance_bp", __name__)


@compliance_bp.route("/summary", methods=["GET"])
@token_required
def get_compliance_summary():
    """Retrieve organization-wide compliance summary metrics."""
    summary = ComplianceService.get_compliance_summary()
    return success_response(data=summary, message="Compliance summary retrieved.")


@compliance_bp.route("/employee/<emp_id>", methods=["GET"])
@token_required
def get_employee_compliance(emp_id):
    """Retrieve compliance status and details for an individual employee."""
    # Force calculation or fetch existing
    record, err = ComplianceService.calculate_employee_compliance(emp_id)
    if err:
        return error_response(message=err, error_code="EMPLOYEE_NOT_FOUND", status_code=404)

    return success_response(
        data=record.to_dict(),
        message="Employee compliance details retrieved."
    )


@compliance_bp.route("/expired", methods=["GET"])
@roles_required("ADMIN", "HR")
def get_expired_documents():
    """Retrieve employees with currently expired documents."""
    data = ComplianceService.get_employees_with_expired_documents()
    return success_response(data=data, message=f"Retrieved {len(data)} employees with expired documents.")


@compliance_bp.route("/expiring", methods=["GET"])
@roles_required("ADMIN", "HR")
def get_expiring_documents():
    """Retrieve employees with documents expiring within threshold (default 30 days)."""
    window = request.args.get("window_days", 30)
    try:
        window_days = int(window)
    except (ValueError, TypeError):
        window_days = 30

    data = ComplianceService.get_employees_with_expiring_documents(window_days=window_days)
    return success_response(data=data, message=f"Retrieved {len(data)} employees with documents expiring in {window_days} days.")


@compliance_bp.route("/missing", methods=["GET"])
@roles_required("ADMIN", "HR")
def get_missing_documents():
    """Retrieve employees with missing mandatory documents."""
    dept = request.args.get("department")
    data = ComplianceService.get_employees_with_missing_documents(department=dept)
    return success_response(data=data, message=f"Retrieved {len(data)} employees with missing mandatory documents.")


@compliance_bp.route("/recalculate", methods=["POST"])
@roles_required("ADMIN", "HR")
def recalculate_compliance():
    """Trigger system-wide compliance recalculation for all active employees."""
    count = ComplianceService.recalculate_all_employees()
    return success_response(
        data={"evaluated_employees": count},
        message=f"Compliance recalculated successfully for {count} active employees."
    )
