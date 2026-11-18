from flask import Blueprint, request
from app.services.notification_service import NotificationService
from app.services.auth_service import token_required, roles_required
from app.utils.response_handler import success_response, error_response, paginated_response
from app.utils.validators import validate_pagination_params
from app.models.notification import Notification

notification_bp = Blueprint("notification_bp", __name__)


@notification_bp.route("", methods=["GET"])
@token_required
def get_notifications():
    """Retrieve notifications with optional employee and status filters."""
    emp_id = request.args.get("employee_id")
    status = request.args.get("status")
    page, per_page = validate_pagination_params(
        request.args.get("page"),
        request.args.get("per_page")
    )

    items, total = NotificationService.get_notifications(
        employee_id=emp_id,
        status=status,
        page=page,
        per_page=per_page
    )
    return paginated_response(
        items=items,
        total=total,
        page=page,
        per_page=per_page,
        message="Notifications retrieved successfully."
    )


@notification_bp.route("/<int:notif_id>", methods=["GET"])
@token_required
def get_notification(notif_id):
    """Retrieve a single notification by ID."""
    from app.extensions import db
    notif = db.session.get(Notification, notif_id)
    if not notif:
        return error_response(f"Notification with ID {notif_id} not found.", "NOT_FOUND", status_code=404)
    return success_response(data=notif.to_dict(), message="Notification retrieved.")


@notification_bp.route("/<int:notif_id>/read", methods=["PUT"])
@token_required
def mark_read(notif_id):
    """Mark notification as READ."""
    notif, err = NotificationService.mark_notification_read(notif_id)
    if err:
        return error_response(err, "NOT_FOUND", status_code=404)
    return success_response(data=notif.to_dict(), message="Notification marked as read.")


@notification_bp.route("/generate-reminders", methods=["POST"])
@roles_required("ADMIN", "HR")
def trigger_reminders():
    """Trigger automated reminder generation for all compliance conditions."""
    result = NotificationService.generate_all_reminders()
    return success_response(data=result, message="Reminders generated successfully.")
