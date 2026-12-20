from flask import Blueprint, request, send_file
from app.services.document_service import DocumentService
from app.services.auth_service import token_required, roles_required
from app.utils.response_handler import success_response, error_response
from app.repositories.database_repository import DocumentRepository
from app.extensions import db

document_types_bp = Blueprint("document_types_bp", __name__)
document_bp = Blueprint("document_bp", __name__)


# =============================================================================
# DOCUMENT TYPES ROUTES (/api/document-types)
# =============================================================================

@document_types_bp.route("", methods=["POST"])
@roles_required("ADMIN", "HR")
def create_document_type():
    """Create a new document type in the master directory."""
    data = request.get_json() or {}
    actor = getattr(request, "current_user", None)
    actor_id = actor.username if actor else "SYSTEM"

    doc_type, err = DocumentService.create_document_type(data, actor_id=actor_id)
    if err:
        return error_response(message=err, error_code="DOCUMENT_TYPE_CREATION_FAILED", status_code=400)

    return success_response(
        data=doc_type.to_dict(),
        message="Document type created successfully.",
        status_code=201
    )


@document_types_bp.route("", methods=["GET"])
@token_required
def list_document_types():
    """Retrieve all document types with optional filters."""
    status = request.args.get("status")
    mandatory_only = request.args.get("mandatory", "false").lower() == "true"
    query = request.args.get("query")

    types = DocumentService.get_document_types(
        status=status,
        mandatory_only=mandatory_only,
        query=query
    )
    return success_response(data=types, message="Document types retrieved successfully.")


@document_types_bp.route("/<int:doc_type_id>", methods=["GET"])
@token_required
def get_document_type(doc_type_id):
    """Retrieve single document type by ID."""
    doc_type = DocumentService.get_document_type_by_id(doc_type_id)
    if not doc_type:
        return error_response(
            message=f"Document type with ID {doc_type_id} not found.",
            error_code="DOCUMENT_TYPE_NOT_FOUND",
            status_code=404
        )
    return success_response(data=doc_type, message="Document type retrieved.")


@document_types_bp.route("/<int:doc_type_id>", methods=["PUT"])
@roles_required("ADMIN", "HR")
def update_document_type(doc_type_id):
    """Update an existing document type."""
    data = request.get_json() or {}
    actor = getattr(request, "current_user", None)
    actor_id = actor.username if actor else "SYSTEM"

    doc_type, err = DocumentService.update_document_type(doc_type_id, data, actor_id=actor_id)
    if err:
        status_code = 404 if "not found" in err.lower() else 400
        return error_response(message=err, error_code="DOCUMENT_TYPE_UPDATE_FAILED", status_code=status_code)

    return success_response(data=doc_type.to_dict(), message="Document type updated successfully.")


# =============================================================================
# EMPLOYEE DOCUMENTS ROUTES (/api/documents)
# =============================================================================

@document_bp.route("", methods=["GET"])
@token_required
def list_documents():
    """Retrieve all employee documents with optional status, employee_id, and search query filters."""
    status = request.args.get("status")
    emp_id = request.args.get("employee_id")
    doc_type_id = request.args.get("document_type_id")
    query = request.args.get("query")

    actor = getattr(request, "current_user", None)
    if actor and actor.role == "EMPLOYEE":
        # Strict isolation: Employees can only view their own documents
        emp_id = actor.username

    docs = DocumentService.get_all_documents(
        status=status,
        employee_id=emp_id,
        document_type_id=doc_type_id,
        query=query
    )
    return success_response(data=docs, message=f"Retrieved {len(docs)} documents.")


@document_bp.route("/<int:doc_id>", methods=["GET"])
@token_required
def get_document_details(doc_id):
    """Retrieve details and verification history for a document."""
    details = DocumentService.get_document_details(doc_id)
    if not details:
        return error_response(
            message=f"Document with ID {doc_id} not found.",
            error_code="DOCUMENT_NOT_FOUND",
            status_code=404
        )
    return success_response(data=details, message="Document details retrieved.")


@document_bp.route("/<int:doc_id>", methods=["PUT"])
@roles_required("ADMIN", "HR")
def update_document_metadata(doc_id):
    """Update document metadata (e.g. expiry date)."""
    doc = DocumentRepository.get_by_id(doc_id)
    if not doc:
        return error_response(f"Document with ID {doc_id} not found.", "DOCUMENT_NOT_FOUND", status_code=404)

    data = request.get_json() or {}
    if "expiry_date" in data:
        from app.utils.validators import validate_date
        valid, parsed = validate_date(data["expiry_date"], "expiry_date")
        if not valid:
            return error_response(parsed, "INVALID_DATE", status_code=400)
        doc.expiry_date = parsed

    db.session.commit()
    return success_response(data=doc.to_dict(), message="Document metadata updated.")


@document_bp.route("/<int:doc_id>/download", methods=["GET"])
@token_required
def download_document(doc_id):
    """Securely stream/download document file without revealing server paths."""
    doc = DocumentRepository.get_by_id(doc_id)
    if not doc:
        return error_response(f"Document with ID {doc_id} not found.", "DOCUMENT_NOT_FOUND", status_code=404)

    # Security check: If authenticated user has role 'EMPLOYEE', they must be the owner of the document
    actor = getattr(request, "current_user", None)
    if actor and actor.role == "EMPLOYEE" and actor.username != doc.employee_id:
        return error_response(
            "Access forbidden: You do not have permission to access another employee's document.",
            "FORBIDDEN",
            status_code=403
        )

    file_path, err = DocumentService.get_physical_file_path(doc_id)
    if err:
        return error_response(message=err, error_code="FILE_NOT_FOUND", status_code=404)

    return send_file(
        path_or_file=file_path,
        as_attachment=True,
        download_name=doc.file_name
    )
