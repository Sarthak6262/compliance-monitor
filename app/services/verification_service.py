from datetime import datetime, timezone
from app.extensions import db
from app.models.employee_document import EmployeeDocument
from app.models.verification import DocumentVerification
from app.models.notification import Notification
from app.repositories.database_repository import (
    DocumentRepository,
    AuditLogRepository,
    NotificationRepository
)
from app.services.compliance_service import ComplianceService


class VerificationService:
    """Document Verification and HR Review Workflow Service."""

    @staticmethod
    def start_review(document_id, reviewer_id="HR_OFFICER", reviewer_role="HR"):
        """Transition document status from SUBMITTED to UNDER_REVIEW."""
        doc = DocumentRepository.get_by_id(document_id)
        if not doc:
            return None, f"Document with ID {document_id} not found."

        if doc.verification_status != "SUBMITTED":
            return None, f"Cannot start review: Document is currently in status '{doc.verification_status}'."

        doc.verification_status = "UNDER_REVIEW"

        verification = DocumentVerification(
            document_id=doc.id,
            action="REVIEW_STARTED",
            reviewer_id=str(reviewer_id),
            reviewer_role=reviewer_role,
            comments="Document review initiated by HR."
        )
        db.session.add(verification)

        AuditLogRepository.log(
            user_id=reviewer_id,
            action="DOCUMENT_REVIEW_STARTED",
            entity="EmployeeDocument",
            entity_id=doc.id,
            description=f"{doc.employee_id} - Document review started for {doc.document_type.document_name}",
            commit=False
        )

        db.session.commit()
        return doc, None

    @staticmethod
    def verify_document(document_id, reviewer_id="HR_OFFICER", reviewer_role="HR", comments=None):
        """Approve and verify an employee document."""
        doc = DocumentRepository.get_by_id(document_id)
        if not doc:
            return None, f"Document with ID {document_id} not found."

        if doc.verification_status not in ("SUBMITTED", "UNDER_REVIEW"):
            return None, f"Cannot verify document: Current status is '{doc.verification_status}'."

        doc.verification_status = "VERIFIED"

        verification = DocumentVerification(
            document_id=doc.id,
            action="VERIFIED",
            reviewer_id=str(reviewer_id),
            reviewer_role=reviewer_role,
            comments=comments or "Document verified and approved."
        )
        db.session.add(verification)

        # Mark any pending/rejection notifications for this document as READ
        pending_notifs = Notification.query.filter_by(
            employee_id=doc.employee_id,
            document_id=doc.id,
            status="UNREAD"
        ).all()
        for notif in pending_notifs:
            notif.status = "READ"
            notif.read_at = datetime.now(timezone.utc)

        # Recalculate compliance
        ComplianceService.calculate_employee_compliance(doc.employee_id, auto_commit=False)

        # Audit log
        AuditLogRepository.log(
            user_id=reviewer_id,
            action="DOCUMENT_VERIFIED",
            entity="EmployeeDocument",
            entity_id=doc.id,
            description=f"{doc.employee_id} - {doc.document_type.document_name} Verified",
            commit=False
        )

        db.session.commit()
        return doc, None

    @staticmethod
    def reject_document(document_id, rejection_reason, reviewer_id="HR_OFFICER", reviewer_role="HR", comments=None):
        """Reject an employee document with a mandatory rejection reason."""
        if not rejection_reason or not str(rejection_reason).strip():
            return None, "Rejection reason is mandatory when rejecting a document."

        doc = DocumentRepository.get_by_id(document_id)
        if not doc:
            return None, f"Document with ID {document_id} not found."

        if doc.verification_status not in ("SUBMITTED", "UNDER_REVIEW"):
            return None, f"Cannot reject document: Current status is '{doc.verification_status}'."

        doc.verification_status = "REJECTED"

        verification = DocumentVerification(
            document_id=doc.id,
            action="REJECTED",
            rejection_reason=rejection_reason.strip(),
            reviewer_id=str(reviewer_id),
            reviewer_role=reviewer_role,
            comments=comments
        )
        db.session.add(verification)

        # Generate Actionable Notification for Employee
        notif = Notification(
            employee_id=doc.employee_id,
            document_id=doc.id,
            document_type_id=doc.document_type_id,
            notification_type="REJECTED_DOCUMENT",
            title=f"Document Rejected: {doc.document_type.document_name}",
            message=f"Your submitted document '{doc.document_type.document_name}' was rejected by HR. Reason: {rejection_reason.strip()}",
            action_required="Please review the rejection reason and upload a corrected document."
        )
        db.session.add(notif)

        # Recalculate compliance
        ComplianceService.calculate_employee_compliance(doc.employee_id, auto_commit=False)

        # Audit log
        AuditLogRepository.log(
            user_id=reviewer_id,
            action="DOCUMENT_REJECTED",
            entity="EmployeeDocument",
            entity_id=doc.id,
            description=f"{doc.employee_id} - {doc.document_type.document_name} Rejected. Reason: {rejection_reason.strip()}",
            commit=False
        )

        db.session.commit()
        return doc, None

    @staticmethod
    def get_pending_documents(threshold_days=None):
        """Retrieve documents pending verification."""
        docs = DocumentRepository.get_pending_verification(threshold_days=threshold_days)
        return [d.to_dict(include_employee=True) for d in docs]
