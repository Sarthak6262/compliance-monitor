from datetime import date, datetime, timezone, timedelta
from flask import current_app
from app.extensions import db
from app.models.notification import Notification
from app.models.employee_document import EmployeeDocument
from app.models.document_type import DocumentType
from app.repositories.database_repository import (
    EmployeeRepository,
    DocumentTypeRepository,
    DocumentRepository,
    ComplianceRepository,
    NotificationRepository
)
from app.utils.logger import get_compliance_logger


class NotificationService:
    """Service generating and managing compliance notifications and reminders."""

    @staticmethod
    def generate_all_reminders():
        """
        Scan system and generate reminders for:
        1. Missing mandatory documents
        2. Expired documents
        3. Documents expiring within 30 days
        4. Pending verification beyond threshold
        """
        logger = get_compliance_logger()
        missing_count = NotificationService.generate_missing_document_reminders()
        expired_count = NotificationService.generate_expired_document_reminders()
        expiring_count = NotificationService.generate_expiring_document_reminders()
        pending_count = NotificationService.generate_pending_verification_reminders()

        total_generated = missing_count + expired_count + expiring_count + pending_count
        logger.info(
            f"Reminder sweep complete: generated {total_generated} reminders (missing: {missing_count}, expired: {expired_count}, expiring: {expiring_count}, pending: {pending_count})"
        )
        return {
            "total_generated": total_generated,
            "missing_reminders": missing_count,
            "expired_reminders": expired_count,
            "expiring_reminders": expiring_count,
            "pending_reminders": pending_count
        }

    @staticmethod
    def generate_missing_document_reminders():
        """Create reminders for employees missing mandatory documents."""
        count = 0
        employees = EmployeeRepository.get_all_active()
        mandatory_types = DocumentTypeRepository.get_mandatory_types()

        for emp in employees:
            applicable = [
                dt for dt in mandatory_types
                if dt.applicable_to == "ALL" or dt.applicable_to.upper() == emp.employment_status.upper()
            ]
            active_docs = EmployeeDocument.query.filter_by(
                employee_id=emp.employee_id,
                is_active=True
            ).all()
            verified_type_ids = {d.document_type_id for d in active_docs if d.verification_status == "VERIFIED"}

            for req in applicable:
                if req.id not in verified_type_ids:
                    # Check if unread reminder already exists
                    existing = NotificationRepository.get_active_notification(
                        employee_id=emp.employee_id,
                        notification_type="MISSING_DOCUMENT",
                        doc_type_id=req.id
                    )
                    if not existing:
                        notif = Notification(
                            employee_id=emp.employee_id,
                            document_type_id=req.id,
                            notification_type="MISSING_DOCUMENT",
                            title=f"Action Required: Missing {req.document_name}",
                            message=f"Employee: {emp.employee_id}\nDocument: {req.document_name}\nStatus: NOT_SUBMITTED",
                            action_required="Submit the mandatory document within 5 days to ensure organizational compliance.",
                            due_date=date.today() + timedelta(days=5)
                        )
                        db.session.add(notif)
                        count += 1
        db.session.commit()
        return count

    @staticmethod
    def generate_expired_document_reminders():
        """Create reminders for expired active documents."""
        count = 0
        expired_docs = EmployeeDocument.query.filter(
            EmployeeDocument.is_active.is_(True),
            EmployeeDocument.expiry_date.isnot(None),
            EmployeeDocument.expiry_date < date.today()
        ).all()

        for doc in expired_docs:
            existing = NotificationRepository.get_active_notification(
                employee_id=doc.employee_id,
                notification_type="EXPIRED_DOCUMENT",
                doc_id=doc.id
            )
            if not existing:
                notif = Notification(
                    employee_id=doc.employee_id,
                    document_id=doc.id,
                    document_type_id=doc.document_type_id,
                    notification_type="EXPIRED_DOCUMENT",
                    title=f"Document Expired: {doc.document_type.document_name}",
                    message=f"Employee: {doc.employee_id}\nDocument: {doc.document_type.document_name}\nStatus: EXPIRED on {doc.expiry_date}",
                    action_required="Renew and submit an updated document immediately."
                )
                db.session.add(notif)
                count += 1
        db.session.commit()
        return count

    @staticmethod
    def generate_expiring_document_reminders():
        """Create reminders for documents expiring within 30 days."""
        count = 0
        warning_days = current_app.config.get("EXPIRY_WARNING_DAYS", 30)
        expiring_docs = DocumentRepository.get_expiring_documents(window_days=warning_days)

        for doc in expiring_docs:
            days_left = (doc.expiry_date - date.today()).days
            existing = NotificationRepository.get_active_notification(
                employee_id=doc.employee_id,
                notification_type="EXPIRING_DOCUMENT",
                doc_id=doc.id
            )
            if not existing:
                notif = Notification(
                    employee_id=doc.employee_id,
                    document_id=doc.id,
                    document_type_id=doc.document_type_id,
                    notification_type="EXPIRING_DOCUMENT",
                    title=f"Document Expiring Soon: {doc.document_type.document_name}",
                    message=f"Employee: {doc.employee_id}\nDocument: {doc.document_type.document_name}\nExpiry Date: {doc.expiry_date} ({days_left} days remaining)",
                    action_required=f"Please initiate document renewal prior to {doc.expiry_date}.",
                    due_date=doc.expiry_date
                )
                db.session.add(notif)
                count += 1
        db.session.commit()
        return count

    @staticmethod
    def generate_pending_verification_reminders():
        """Create reminders for documents pending verification beyond threshold."""
        count = 0
        threshold_days = current_app.config.get("VERIFICATION_PENDING_THRESHOLD_DAYS", 7)
        pending_docs = DocumentRepository.get_pending_verification(threshold_days=threshold_days)

        for doc in pending_docs:
            existing = NotificationRepository.get_active_notification(
                employee_id=doc.employee_id,
                notification_type="PENDING_VERIFICATION",
                doc_id=doc.id
            )
            if not existing:
                notif = Notification(
                    employee_id=doc.employee_id,
                    document_id=doc.id,
                    document_type_id=doc.document_type_id,
                    notification_type="PENDING_VERIFICATION",
                    title=f"Verification Overdue: {doc.document_type.document_name}",
                    message=f"Document '{doc.document_type.document_name}' submitted on {doc.submission_date.date()} is awaiting HR verification.",
                    action_required="HR department action required: Review and verify/reject document."
                )
                db.session.add(notif)
                count += 1
        db.session.commit()
        return count

    @staticmethod
    def mark_notification_read(notification_id):
        """Mark an individual notification as read."""
        notif = db.session.get(Notification, notification_id)
        if not notif:
            return None, "Notification not found."

        notif.status = "READ"
        notif.read_at = datetime.now(timezone.utc)
        db.session.commit()
        return notif, None

    @staticmethod
    def get_notifications(employee_id=None, status=None, page=1, per_page=20):
        """Retrieve paginated notifications."""
        if employee_id:
            items, total = NotificationRepository.get_employee_notifications(
                employee_id=employee_id,
                status=status,
                page=page,
                per_page=per_page
            )
        else:
            items, total = NotificationRepository.get_all_notifications(
                status=status,
                page=page,
                per_page=per_page
            )
        return [n.to_dict() for n in items], total
