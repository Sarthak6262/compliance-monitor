import os
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging(app):
    """
    Configure application-wide logging with separated log files:
    - application.log: General information and lifecycle events
    - errors.log: Warning, error, and critical events
    - compliance.log: Compliance, verification, and audit specific events
    """
    log_dir = Path(app.config.get("LOG_DIR", Path(__file__).resolve().parent.parent.parent / "logs"))
    log_dir.mkdir(parents=True, exist_ok=True)

    log_level_name = app.config.get("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_name, logging.INFO)

    log_format = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s [%(pathname)s:%(lineno)d]: %(message)s"
    )

    # 1. Main Application Log
    app_handler = RotatingFileHandler(
        log_dir / "application.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8"
    )
    app_handler.setLevel(log_level)
    app_handler.setFormatter(log_format)

    # 2. Error Log
    error_handler = RotatingFileHandler(
        log_dir / "errors.log",
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    error_handler.setLevel(logging.WARNING)
    error_handler.setFormatter(log_format)

    # Attach handlers to Flask app logger
    app.logger.setLevel(log_level)
    app.logger.addHandler(app_handler)
    app.logger.addHandler(error_handler)

    # Also log to console in development
    if app.config.get("DEBUG", False):
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)
        console_handler.setFormatter(log_format)
        app.logger.addHandler(console_handler)

    # 3. Dedicated Compliance Logger
    compliance_logger = logging.getLogger("compliance")
    compliance_logger.setLevel(logging.INFO)
    compliance_handler = RotatingFileHandler(
        log_dir / "compliance.log",
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8"
    )
    compliance_handler.setFormatter(log_format)
    compliance_logger.addHandler(compliance_handler)
    compliance_logger.propagate = False

    app.logger.info("Logging system initialized successfully.")
    return app.logger


def get_compliance_logger():
    """Retrieve the dedicated compliance logger."""
    return logging.getLogger("compliance")
