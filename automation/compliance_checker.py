import os
import sys
from pathlib import Path
from datetime import date

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.services.compliance_service import ComplianceService
from app.repositories.database_repository import AuditLogRepository
from app.utils.logger import get_compliance_logger


def run_compliance_check():
    """
    Independent Compliance Evaluation Service (Module 5 & 6):
    1. Scan all active employees.
    2. Recalculate compliance scores, classifications, and missing documents.
    3. Persist updated compliance records.
    4. Record execution audit logs.
    """
    app = create_app(os.getenv("FLASK_ENV", "development"))
    with app.app_context():
        logger = get_compliance_logger()
        today = date.today()
        logger.info(f"--- Starting automated full compliance sweep as of {today} ---")

        total_evaluated = ComplianceService.recalculate_all_employees(as_of_date=today)
        summary = ComplianceService.get_compliance_summary()

        AuditLogRepository.log(
            user_id="SYSTEM_CRON",
            action="COMPLIANCE_SWEEP_EXECUTED",
            entity="System",
            entity_id="AUTOMATION",
            description=f"System compliance sweep evaluated {total_evaluated} active employees"
        )

        logger.info(f"Compliance sweep finished: evaluated {total_evaluated} employees. Summary: {summary}")
        return {
            "execution_date": today.isoformat(),
            "total_evaluated": total_evaluated,
            "metrics": summary
        }


if __name__ == "__main__":
    result = run_compliance_check()
    print("\n--- Compliance Sweep Results ---")
    print(f"  Total Employees Evaluated: {result['total_evaluated']}")
    for k, v in result["metrics"].items():
        print(f"  {k}: {v}")
