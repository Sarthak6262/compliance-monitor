import os
import sys
from pathlib import Path
from datetime import date

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.services.compliance_service import ComplianceService
from app.services.notification_service import NotificationService
from app.models.employee_document import EmployeeDocument
from app.repositories.database_repository import AuditLogRepository
from app.utils.logger import get_compliance_logger


def run_expiry_check():
    """
    Independent Expiry Monitoring Service (Module 8):
    1. Retrieve active employee documents.
    2. Check document expiry dates.
    3. Identify expired documents and update status.
    4. Trigger compliance recalculation for affected employees.
    5. Generate notifications.
    6. Record execution audit log.
    """
    app = create_app(os.getenv("FLASK_ENV", "development"))
    with app.app_context():
        logger = get_compliance_logger()
        today = date.today()
        logger.info(f"--- Starting automated document expiry check as of {today} ---")

        # 1. Fetch expired active documents not yet marked EXPIRED
        expired_docs = EmployeeDocument.query.filter(
            EmployeeDocument.is_active.is_(True),
            EmployeeDocument.expiry_date.isnot(None),
            EmployeeDocument.expiry_date < today,
            EmployeeDocument.verification_status != "EXPIRED"
        ).all()

        affected_emp_ids = set()
        for doc in expired_docs:
            doc.verification_status = "EXPIRED"
            affected_emp_ids.add(doc.employee_id)
            logger.warning(
                f"Document ID {doc.id} ({doc.file_name}) of employee {doc.employee_id} expired on {doc.expiry_date}."
            )

        # 2. Recalculate compliance for all affected employees
        for emp_id in affected_emp_ids:
            ComplianceService.calculate_employee_compliance(emp_id, as_of_date=today)

        # 3. Generate expired and expiring reminders
        expired_notifs = NotificationService.generate_expired_document_reminders()
        expiring_notifs = NotificationService.generate_expiring_document_reminders()

        # 4. Audit Log
        AuditLogRepository.log(
            user_id="SYSTEM_CRON",
            action="EXPIRY_CHECK_EXECUTED",
            entity="System",
            entity_id="AUTOMATION",
            description=f"Expiry check completed: {len(expired_docs)} expired, {expired_notifs} expired reminders, {expiring_notifs} expiring reminders"
        )

        summary = {
            "execution_date": today.isoformat(),
            "expired_documents_found": len(expired_docs),
            "affected_employees": len(affected_emp_ids),
            "expired_reminders_generated": expired_notifs,
            "expiring_reminders_generated": expiring_notifs
        }
        logger.info(f"Expiry check finished successfully: {summary}")
        return summary


if __name__ == "__main__":
    result = run_expiry_check()
    print("\n--- Document Expiry Monitoring Results ---")
    for k, v in result.items():
        print(f"  {k}: {v}")
