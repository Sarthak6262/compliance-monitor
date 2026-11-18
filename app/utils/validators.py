import re
from datetime import datetime, date

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
EMPLOYEE_ID_REGEX = re.compile(r"^[A-Za-z0-9_-]{3,20}$")

VALID_EMPLOYMENT_STATUSES = {"ACTIVE", "INACTIVE", "PROBATION", "TERMINATED", "ON_LEAVE"}
VALID_DOCUMENT_STATUSES = {
    "NOT_SUBMITTED",
    "SUBMITTED",
    "UNDER_REVIEW",
    "VERIFIED",
    "REJECTED",
    "EXPIRED"
}


def validate_required_fields(data, required_fields):
    """
    Check for missing or empty required fields in a request dictionary.
    Returns (is_valid, missing_or_empty_fields).
    """
    if not isinstance(data, dict):
        return False, ["Payload must be a JSON object"]

    missing = []
    for field in required_fields:
        val = data.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
    return len(missing) == 0, missing


def validate_email(email):
    """
    Validate email address format.
    """
    if not email or not isinstance(email, str):
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def validate_employee_id(emp_id):
    """
    Validate employee ID format (alphanumeric, underscores, hyphens, 3-20 chars).
    """
    if not emp_id or not isinstance(emp_id, str):
        return False
    return bool(EMPLOYEE_ID_REGEX.match(emp_id.strip()))


def validate_date(date_val, field_name="date"):
    """
    Validate a date string (ISO YYYY-MM-DD) or date object.
    Returns (is_valid, parsed_date_or_error_message).
    """
    if isinstance(date_val, (date, datetime)):
        if isinstance(date_val, datetime):
            return True, date_val.date()
        return True, date_val

    if not date_val or not isinstance(date_val, str):
        return False, f"{field_name} must be a valid date string in YYYY-MM-DD format"

    try:
        parsed = datetime.strptime(date_val.strip(), "%Y-%m-%d").date()
        return True, parsed
    except ValueError:
        return False, f"{field_name} must follow YYYY-MM-DD format (got '{date_val}')"


def validate_employment_status(status):
    """
    Validate employee status against allowed choices.
    """
    if not status or not isinstance(status, str):
        return False
    return status.strip().upper() in VALID_EMPLOYMENT_STATUSES


def validate_pagination_params(page_raw, per_page_raw, default_page=1, default_per_page=20, max_per_page=100):
    """
    Sanitize and validate page and per_page parameters.
    """
    try:
        page = int(page_raw) if page_raw is not None else default_page
        if page < 1:
            page = default_page
    except (ValueError, TypeError):
        page = default_page

    try:
        per_page = int(per_page_raw) if per_page_raw is not None else default_per_page
        if per_page < 1:
            per_page = default_per_page
        elif per_page > max_per_page:
            per_page = max_per_page
    except (ValueError, TypeError):
        per_page = default_per_page

    return page, per_page
