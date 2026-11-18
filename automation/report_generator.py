import os
import sys
from pathlib import Path
from datetime import datetime

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import create_app
from app.services.report_service import ReportService


def run_report_generation(output_dir=None):
    """
    Automated Executive Compliance Report Generator (Section 9):
    1. Produces full compliance summary text.
    2. Exports CSV data table.
    3. Saves generated artifacts to documents/reports/
    """
    app = create_app(os.getenv("FLASK_ENV", "development"))
    with app.app_context():
        base_dir = Path(__file__).resolve().parent.parent
        target_dir = Path(output_dir) if output_dir else base_dir / "documents" / "reports"
        target_dir.mkdir(parents=True, exist_ok=True)

        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 1. Generate text and JSON summary
        report_data = ReportService.generate_organization_compliance_report()
        text_filename = target_dir / f"compliance_summary_{timestamp_str}.txt"
        with open(text_filename, "w", encoding="utf-8") as f:
            f.write(report_data["summary_text"])

        # 2. Generate CSV export
        csv_content = ReportService.export_compliance_csv()
        csv_filename = target_dir / f"compliance_dataset_{timestamp_str}.csv"
        with open(csv_filename, "w", encoding="utf-8") as f:
            f.write(csv_content)

        return {
            "summary_text": report_data["summary_text"],
            "text_report_path": str(text_filename),
            "csv_report_path": str(csv_filename),
            "overview": report_data["overview"]
        }


if __name__ == "__main__":
    result = run_report_generation()
    print(result["summary_text"])
    print(f"\nSaved Reports:\n - Text: {result['text_report_path']}\n - CSV:  {result['csv_report_path']}")
