from flask import Blueprint, request
from app.services.verification_service import VerificationService
from app.services.auth_service import roles_required
from app.utils.response_handler import success_response, error_response

verification_bp = Blueprint("verification_bp", __name__)


@verification_bp.route("/pending", methods=["GET"])
@roles_required("ADMIN", "HR")
def list_pending_documents():
    """Retrieve all documents pending verification."""
    threshold = request.args.get("threshold_days")
    threshold_days = int(threshold) if threshold and threshold.isdigit() else None

    pending_docs = VerificationService.get_pending_documents(threshold_days=threshold_days)
    return success_response(
        data=pending_docs,
        message=f"Retrieved {len(pending_docs)} documents pending verification."
    )


@verification_bp.route("/<int:doc_id>/review", methods=["PUT"])
@roles_required("ADMIN", "HR")
def start_document_review(doc_id):
    """Mark a submitted document as UNDER_REVIEW."""
    actor = getattr(request, "current_user", None)
    reviewer_id = actor.username if actor else "HR_OFFICER"
    reviewer_role = actor.role if actor else "HR"

    doc, err = VerificationService.start_review(
        document_id=doc_id,
        reviewer_id=reviewer_id,
        reviewer_role=reviewer_role
    )
    if err:
        status_code = 404 if "not found" in err.lower() else 400
        return error_response(message=err, error_code="REVIEW_START_FAILED", status_code=status_code)

    return success_response(
        data=doc.to_dict(),
        message="Document review started. Status updated to UNDER_REVIEW."
    )


@verification_bp.route("/<int:doc_id>/verify", methods=["PUT"])
@roles_required("ADMIN", "HR")
def verify_document(doc_id):
    """Approve and verify an employee document."""
    data = request.get_json() or {}
    comments = data.get("comments")

    actor = getattr(request, "current_user", None)
    reviewer_id = actor.username if actor else "HR_OFFICER"
    reviewer_role = actor.role if actor else "HR"

    doc, err = VerificationService.verify_document(
        document_id=doc_id,
        reviewer_id=reviewer_id,
        reviewer_role=reviewer_role,
        comments=comments
    )
    if err:
        status_code = 404 if "not found" in err.lower() else 400
        return error_response(message=err, error_code="VERIFICATION_FAILED", status_code=status_code)

    return success_response(
        data=doc.to_dict(),
        message="Document verified and approved successfully."
    )


@verification_bp.route("/<int:doc_id>/reject", methods=["PUT"])
@roles_required("ADMIN", "HR")
def reject_document(doc_id):
    """Reject an employee document with a mandatory rejection reason."""
    data = request.get_json() or {}
    rejection_reason = data.get("rejection_reason")
    comments = data.get("comments")

    if not rejection_reason or not str(rejection_reason).strip():
        return error_response(
            message="Field 'rejection_reason' is required to reject a document.",
            error_code="REJECTION_REASON_REQUIRED",
            status_code=400
        )

    actor = getattr(request, "current_user", None)
    reviewer_id = actor.username if actor else "HR_OFFICER"
    reviewer_role = actor.role if actor else "HR"

    doc, err = VerificationService.reject_document(
        document_id=doc_id,
        rejection_reason=rejection_reason,
        reviewer_id=reviewer_id,
        reviewer_role=reviewer_role,
        comments=comments
    )
    if err:
        status_code = 404 if "not found" in err.lower() else 400
        return error_response(message=err, error_code="REJECTION_FAILED", status_code=status_code)

    return success_response(
        data=doc.to_dict(),
        message="Document rejected and employee notified successfully."
    )
