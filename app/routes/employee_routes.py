from flask import Blueprint, request
from app.services.employee_service import EmployeeService
from app.services.document_service import DocumentService
from app.services.auth_service import token_required, roles_required
from app.utils.response_handler import success_response, error_response, paginated_response
from app.utils.validators import validate_pagination_params

employee_bp = Blueprint("employee_bp", __name__)


@employee_bp.route("", methods=["POST"])
@token_required
def create_employee():
    """Register a new employee."""
    data = request.get_json() or {}
    actor = getattr(request, "current_user", None)
    actor_id = actor.username if actor else "SYSTEM"

    employee, err = EmployeeService.create_employee(
        data=data,
        actor_id=actor_id,
        ip_address=request.remote_addr
    )
    if err:
        return error_response(message=err, error_code="EMPLOYEE_CREATION_FAILED", status_code=400)

    return success_response(
        data=employee.to_dict(),
        message="Employee created successfully.",
        status_code=201
    )


@employee_bp.route("", methods=["GET"])
@token_required
def list_employees():
    """Retrieve all employees with search and filtering."""
    query = request.args.get("query")
    department = request.args.get("department")
    status = request.args.get("status")
    page, per_page = validate_pagination_params(
        request.args.get("page"),
        request.args.get("per_page")
    )

    items, total = EmployeeService.list_employees(
        query=query,
        department=department,
        employment_status=status,
        page=page,
        per_page=per_page
    )
    return paginated_response(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        message="Employees retrieved successfully."
    )


@employee_bp.route("/<emp_id>", methods=["GET"])
@token_required
def get_employee(emp_id):
    """Retrieve full employee details including compliance."""
    include_docs = request.args.get("include_documents", "false").lower() == "true"
    employee = EmployeeService.get_employee(emp_id, include_documents=include_docs)
    if not employee:
        return error_response(
            message=f"Employee with ID '{emp_id}' not found.",
            error_code="EMPLOYEE_NOT_FOUND",
            status_code=404
        )
    return success_response(data=employee, message="Employee details retrieved.")


@employee_bp.route("/<emp_id>", methods=["PUT"])
@token_required
def update_employee(emp_id):
    """Update employee details."""
    data = request.get_json() or {}
    actor = getattr(request, "current_user", None)
    actor_id = actor.username if actor else "SYSTEM"

    employee, err = EmployeeService.update_employee(
        emp_id=emp_id,
        data=data,
        actor_id=actor_id,
        ip_address=request.remote_addr
    )
    if err:
        status_code = 404 if "not found" in err.lower() else 400
        return error_response(message=err, error_code="EMPLOYEE_UPDATE_FAILED", status_code=status_code)

    return success_response(data=employee.to_dict(), message="Employee updated successfully.")


@employee_bp.route("/<emp_id>", methods=["DELETE"])
@roles_required("ADMIN")
def deactivate_employee(emp_id):
    """Deactivate employee record (soft delete)."""
    actor = getattr(request, "current_user", None)
    actor_id = actor.username if actor else "ADMIN"

    emp, err = EmployeeService.set_employee_status(
        emp_id=emp_id,
        new_status="INACTIVE",
        actor_id=actor_id,
        ip_address=request.remote_addr
    )
    if err:
        return error_response(message=err, error_code="DEACTIVATION_FAILED", status_code=404)

    return success_response(data=emp.to_dict(), message="Employee deactivated successfully.")


@employee_bp.route("/<emp_id>/documents", methods=["POST"])
@token_required
def submit_employee_document(emp_id):
    """
    Upload and submit a document for an employee.
    Expected form data:
    - document_type_id (int)
    - file (multipart file)
    - expiry_date (optional, YYYY-MM-DD)
    """
    if "file" not in request.files:
        return error_response("No file provided in form-data ('file' key expected).", "FILE_MISSING", status_code=400)

    file = request.files["file"]
    doc_type_id = request.form.get("document_type_id")
    expiry_date = request.form.get("expiry_date")

    if not doc_type_id:
        return error_response("Missing required form parameter 'document_type_id'.", "MISSING_FIELD", status_code=400)

    actor = getattr(request, "current_user", None)
    actor_id = actor.username if actor else "SYSTEM"

    doc, err = DocumentService.submit_document(
        employee_id=emp_id,
        document_type_id=doc_type_id,
        file_storage=file,
        expiry_date_str=expiry_date,
        actor_id=actor_id,
        ip_address=request.remote_addr
    )
    if err:
        return error_response(message=err, error_code="DOCUMENT_SUBMISSION_FAILED", status_code=400)

    # Trigger real-time compliance recalculation for immediate score visibility
    from app.services.compliance_service import ComplianceService
    ComplianceService.calculate_employee_compliance(emp_id)

    return success_response(
        data=doc.to_dict(),
        message="Document uploaded and submitted for review successfully.",
        status_code=201
    )


@employee_bp.route("/<emp_id>/documents", methods=["GET"])
@token_required
def get_employee_documents(emp_id):
    """Retrieve all submitted documents for an employee."""
    status = request.args.get("status")
    active_only = request.args.get("active_only", "true").lower() == "true"

    docs, err = DocumentService.get_employee_documents(
        employee_id=emp_id,
        status=status,
        active_only=active_only
    )
    if err:
        return error_response(message=err, error_code="EMPLOYEE_NOT_FOUND", status_code=404)

    return success_response(data=docs, message="Employee documents retrieved.")
