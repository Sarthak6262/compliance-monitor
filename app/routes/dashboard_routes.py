from flask import Blueprint, request, Response
from app.services.report_service import ReportService
from app.services.auth_service import roles_required
from app.utils.response_handler import success_response

dashboard_bp = Blueprint("dashboard_bp", __name__)


@dashboard_bp.route("/overview", methods=["GET"])
@roles_required("ADMIN", "HR")
def get_dashboard_overview():
    """Retrieve high-level HR compliance executive dashboard metrics."""
    overview = ReportService.get_dashboard_overview()
    return success_response(data=overview, message="Dashboard overview retrieved successfully.")


@dashboard_bp.route("/departments", methods=["GET"])
@roles_required("ADMIN", "HR")
def get_department_metrics():
    """Retrieve compliance metrics grouped by department."""
    dept_stats = ReportService.get_department_statistics()
    return success_response(data=dept_stats, message="Department statistics retrieved successfully.")


@dashboard_bp.route("/report", methods=["GET"])
@roles_required("ADMIN", "HR")
def get_compliance_report():
    """Retrieve full text and JSON enterprise compliance report."""
    report = ReportService.generate_organization_compliance_report()
    return success_response(data=report, message="Compliance report generated.")


@dashboard_bp.route("/export-csv", methods=["GET"])
@roles_required("ADMIN", "HR")
def export_compliance_csv():
    """Export compliance records as a downloadable CSV file."""
    csv_content = ReportService.export_compliance_csv()
    return Response(
        csv_content,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=employee_compliance_report.csv"}
    )
