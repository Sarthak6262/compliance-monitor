import os
import sys
from pathlib import Path

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.services.notification_service import NotificationService
from app.repositories.database_repository import AuditLogRepository
from app.utils.logger import get_compliance_logger


def run_reminder_generation():
    """
    Automated Reminder Generation Service (Module 7):
    - Missing mandatory documents
    - Rejected documents
    - Expiring documents within 30 days
    - Expired documents
    - Overdue pending verification
    """
    app = create_app(os.getenv("FLASK_ENV", "development"))
    with app.app_context():
        logger = get_compliance_logger()
        logger.info("--- Starting automated reminder generator ---")

        results = NotificationService.generate_all_reminders()

        AuditLogRepository.log(
            user_id="SYSTEM_CRON",
            action="REMINDERS_GENERATED",
            entity="System",
            entity_id="AUTOMATION",
            description=f"Generated {results['total_generated']} new compliance reminders"
        )

        logger.info(f"Reminder generation completed: {results}")
        return results


if __name__ == "__main__":
    result = run_reminder_generation()
    print("\n--- Automated Reminder Generation Results ---")
    for k, v in result.items():
        print(f"  {k}: {v}")
