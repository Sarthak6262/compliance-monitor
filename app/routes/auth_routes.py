from flask import Blueprint, request
from app.services.auth_service import AuthService, token_required, roles_required
from app.utils.response_handler import success_response, error_response
from app.utils.validators import validate_required_fields

auth_bp = Blueprint("auth_bp", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate user and issue JWT access token."""
    data = request.get_json() or {}
    is_valid, missing = validate_required_fields(data, ["username", "password"])
    if not is_valid:
        return error_response(f"Missing required fields: {', '.join(missing)}", "VALIDATION_ERROR", status_code=400)

    result, err = AuthService.authenticate(
        username_or_email=data["username"],
        password=data["password"],
        ip_address=request.remote_addr
    )
    if err:
        return error_response(err, "INVALID_CREDENTIALS", status_code=401)

    return success_response(data=result, message="Authentication successful.")


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user account (defaults to HR role)."""
    data = request.get_json() or {}
    is_valid, missing = validate_required_fields(data, ["username", "email", "password"])
    if not is_valid:
        return error_response(f"Missing required fields: {', '.join(missing)}", "VALIDATION_ERROR", status_code=400)

    role = data.get("role", "HR")
    user, err = AuthService.register_user(
        username=data["username"],
        email=data["email"],
        password=data["password"],
        role=role,
        creator_id="SYSTEM"
    )
    if err:
        return error_response(err, "REGISTRATION_FAILED", status_code=400)

    return success_response(data=user.to_dict(), message="User registered successfully.", status_code=201)


@auth_bp.route("/me", methods=["GET"])
@token_required
def get_current_user_profile():
    """Retrieve details of currently authenticated user."""
    return success_response(
        data=request.current_user.to_dict(),
        message="User profile retrieved."
    )
