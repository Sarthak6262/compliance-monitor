import os
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, request
from werkzeug.exceptions import HTTPException

from app.config import config_by_name
from app.extensions import db, migrate, cors
from app.utils.logger import setup_logging
from app.utils.response_handler import error_response, success_response
from app.utils.file_handler import FileValidationError
from app.utils.exceptions import EnterpriseException


def create_app(config_name=None):
    """
    Application factory pattern for the Enterprise Document & Compliance System.
    """
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development").lower()

    app = Flask(__name__)
    config_class = config_by_name.get(config_name, config_by_name["default"])
    app.config.from_object(config_class)

    # Ensure required directories exist
    base_dir = Path(app.root_path).parent
    instance_dir = base_dir / "instance"
    logs_dir = base_dir / "logs"
    docs_dir = Path(app.config.get("UPLOAD_FOLDER", base_dir / "documents"))

    instance_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)

    # Initialize Logging
    setup_logging(app)

    # Initialize Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # Centralized Error Handlers
    register_error_handlers(app)

    # Register Core Healthcheck & Status Route
    @app.route("/api/health", methods=["GET"])
    def health_check():
        return success_response(
            data={
                "status": "healthy",
                "service": "Enterprise Employee Document & Compliance Automation System",
                "environment": config_name,
                "timestamp": datetime.now(timezone.utc).isoformat()
            },
            message="System operational."
        )

    # Register Blueprints (will be imported and registered as blueprints are added)
    register_blueprints(app)

    return app


def register_blueprints(app):
    """
    Register all API modular route blueprints.
    """
    # Blueprints will be connected in Phase 3 & 4
    try:
        from app.routes.employee_routes import employee_bp
        app.register_blueprint(employee_bp, url_prefix="/api/employees")
    except ImportError:
        pass

    try:
        from app.routes.document_routes import document_bp, document_types_bp
        app.register_blueprint(document_types_bp, url_prefix="/api/document-types")
        app.register_blueprint(document_bp, url_prefix="/api/documents")
    except ImportError:
        pass

    try:
        from app.routes.verification_routes import verification_bp
        app.register_blueprint(verification_bp, url_prefix="/api/documents")
    except ImportError:
        pass

    try:
        from app.routes.compliance_routes import compliance_bp
        app.register_blueprint(compliance_bp, url_prefix="/api/compliance")
    except ImportError:
        pass

    try:
        from app.routes.dashboard_routes import dashboard_bp
        app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    except ImportError:
        pass

    try:
        from app.routes.notification_routes import notification_bp
        app.register_blueprint(notification_bp, url_prefix="/api/notifications")
    except ImportError:
        pass

    try:
        from app.routes.auth_routes import auth_bp
        app.register_blueprint(auth_bp, url_prefix="/api/auth")
    except ImportError:
        pass


def register_error_handlers(app):
    """
    Register uniform JSON error handlers for all HTTP and application exceptions.
    """
    @app.errorhandler(EnterpriseException)
    def handle_enterprise_exception(err):
        app.logger.warning(f"Domain exception [{err.error_code}]: {err.message}")
        return error_response(
            message=err.message,
            error_code=err.error_code,
            status_code=err.status_code
        )

    @app.errorhandler(FileValidationError)
    def handle_file_validation_error(err):
        app.logger.warning(f"File validation failed: {str(err)}")
        return error_response(
            message=str(err),
            error_code="FILE_VALIDATION_ERROR",
            status_code=400
        )

    @app.errorhandler(400)
    def handle_bad_request(err):
        description = getattr(err, "description", "Bad Request")
        return error_response(
            message=str(description),
            error_code="BAD_REQUEST",
            status_code=400
        )

    @app.errorhandler(401)
    def handle_unauthorized(err):
        description = getattr(err, "description", "Authentication required")
        return error_response(
            message=str(description),
            error_code="UNAUTHORIZED",
            status_code=401
        )

    @app.errorhandler(403)
    def handle_forbidden(err):
        description = getattr(err, "description", "Access denied")
        return error_response(
            message=str(description),
            error_code="FORBIDDEN",
            status_code=403
        )

    @app.errorhandler(404)
    def handle_not_found(err):
        return error_response(
            message=f"The requested endpoint '{request.path}' was not found.",
            error_code="NOT_FOUND",
            status_code=404
        )

    @app.errorhandler(405)
    def handle_method_not_allowed(err):
        return error_response(
            message=f"HTTP method '{request.method}' not allowed on endpoint '{request.path}'.",
            error_code="METHOD_NOT_ALLOWED",
            status_code=405
        )

    @app.errorhandler(409)
    def handle_conflict(err):
        description = getattr(err, "description", "Resource conflict")
        return error_response(
            message=str(description),
            error_code="CONFLICT",
            status_code=409
        )

    @app.errorhandler(413)
    def handle_large_payload(err):
        return error_response(
            message="Uploaded file payload exceeds maximum permitted limit.",
            error_code="FILE_TOO_LARGE",
            status_code=413
        )

    @app.errorhandler(415)
    def handle_unsupported_media_type(err):
        return error_response(
            message="Unsupported media type.",
            error_code="UNSUPPORTED_MEDIA_TYPE",
            status_code=415
        )

    @app.errorhandler(422)
    def handle_unprocessable_entity(err):
        description = getattr(err, "description", "Unprocessable entity")
        return error_response(
            message=str(description),
            error_code="VALIDATION_ERROR",
            status_code=422
        )

    @app.errorhandler(Exception)
    def handle_unexpected_exception(err):
        # Pass through HTTPExceptions if they weren't caught individually
        if isinstance(err, HTTPException):
            return error_response(
                message=err.description,
                error_code=err.name.upper().replace(" ", "_"),
                status_code=err.code
            )

        app.logger.error(f"Unhandled server exception: {str(err)}", exc_info=True)
        # Never expose stack traces in responses
        return error_response(
            message="An internal server error occurred. Please contact the system administrator.",
            error_code="INTERNAL_SERVER_ERROR",
            status_code=500
        )
