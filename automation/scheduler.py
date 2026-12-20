"""
Automated Compliance Background Scheduler (Section 24).
Provides automated recurring execution of:
1. Document Expiry Checks
2. Missing Document Identification
3. Organization Compliance Recalculation
4. Automated Reminder Generation
5. Compliance Report Snapshot Generation
"""

import os
import sys
import time
import argparse
from pathlib import Path
from datetime import datetime

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from automation.expiry_checker import run_expiry_check
from automation.compliance_checker import run_compliance_check
from automation.reminder_generator import run_reminder_generation
from automation.report_generator import run_report_generation
from app.utils.logger import get_compliance_logger


def execute_daily_compliance_cycle():
    """
    Execute the full end-to-end compliance cycle:
    1. Scan document expiries and flag EXPIRED documents.
    2. Recalculate compliance scores across all employees.
    3. Generate automated in-app and email reminders.
    4. Generate snapshot compliance reports.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n[{timestamp}] ==========================================")
    print(f"[{timestamp}] Starting Daily Compliance Cycle...")
    print(f"[{timestamp}] ==========================================")

    app = create_app(os.getenv("FLASK_ENV", "development"))
    with app.app_context():
        logger = get_compliance_logger()
        logger.info(f"--- Automated Compliance Scheduler Cycle Started at {timestamp} ---")

        # 1. Check Document Expiry
        print("  [Step 1/4] Running Document Expiry Monitoring...")
        expiry_result = run_expiry_check()
        print(f"             Found {expiry_result['expired_documents_found']} newly expired documents.")

        # 2. Recalculate Compliance
        print("  [Step 2/4] Recalculating Full Employee Compliance...")
        comp_result = run_compliance_check()
        print(f"             Evaluated {comp_result['total_evaluated']} active employees.")

        # 3. Generate Reminders
        print("  [Step 3/4] Generating Automated Compliance Reminders...")
        reminder_result = run_reminder_generation()
        print(f"             Created {reminder_result['total_generated']} notifications/reminders.")

        # 4. Generate Reports
        print("  [Step 4/4] Generating Snapshot Compliance Reports...")
        report_result = run_report_generation()
        print(f"             Reports exported to:\n               - {report_result['csv_report_path']}")

        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Daily Compliance Cycle Complete.\n")


def run_scheduler_daemon(interval_seconds=86400, run_immediately=True):
    """
    Run continuous background scheduler looping at specified interval (default 24h = 86400s).
    """
    print(f"Enterprise Compliance Scheduler initialized.")
    print(f"Cycle Interval: {interval_seconds} seconds. Press Ctrl+C to terminate.")

    if run_immediately:
        execute_daily_compliance_cycle()

    try:
        while True:
            time.sleep(interval_seconds)
            execute_daily_compliance_cycle()
    except KeyboardInterrupt:
        print("\nCompliance Scheduler daemon stopped by user.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Enterprise Compliance Scheduler Runner")
    parser.add_argument("--once", action="store_true", help="Run a single compliance cycle and exit immediately")
    parser.add_argument("--interval", type=int, default=86400, help="Loop interval in seconds (default 86400 = 24 hours)")
    args = parser.parse_args()

    if args.once:
        execute_daily_compliance_cycle()
    else:
        run_scheduler_daemon(interval_seconds=args.interval, run_immediately=True)
