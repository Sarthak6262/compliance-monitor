import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


DB_PATH = (BASE_DIR / "instance" / "compliance_system.db").resolve().as_posix()


class BaseConfig:
    """Base configuration with shared defaults."""
    SECRET_KEY = os.getenv("SECRET_KEY", "default-insecure-secret-key-change-in-prod")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "default-jwt-secret-key-change-in-prod")
    JWT_ACCESS_TOKEN_EXPIRES_HOURS = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_HOURS", "24"))

    # Database
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File uploads
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "documents"))
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", str(16 * 1024 * 1024)))  # 16 MB
    ALLOWED_EXTENSIONS = {"pdf", "jpg", "jpeg", "png"}

    # Compliance policy defaults
    EXPIRY_WARNING_DAYS = int(os.getenv("EXPIRY_WARNING_DAYS", "30"))
    VERIFICATION_PENDING_THRESHOLD_DAYS = int(os.getenv("VERIFICATION_PENDING_THRESHOLD_DAYS", "7"))
    COMPLIANCE_HIGH_RISK_THRESHOLD = float(os.getenv("COMPLIANCE_HIGH_RISK_THRESHOLD", "70.0"))
    COMPLIANCE_FULLY_COMPLIANT_THRESHOLD = float(os.getenv("COMPLIANCE_FULLY_COMPLIANT_THRESHOLD", "90.0"))

    # Logging
    LOG_DIR = BASE_DIR / "logs"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

    # Email / SMTP integration (Section 23)
    SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
    SMTP_SENDER = os.getenv("SMTP_SENDER", "compliance@enterprise-org.com")
    EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "false").lower() == "true"


class DevelopmentConfig(BaseConfig):
    """Development environment configuration."""
    DEBUG = True
    TESTING = False
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{DB_PATH}"
    )



from sqlalchemy.pool import StaticPool

class TestingConfig(BaseConfig):
    """Testing environment configuration."""
    DEBUG = False
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {"check_same_thread": False},
        "poolclass": StaticPool,
    }
    UPLOAD_FOLDER = str(BASE_DIR / "documents" / "test_uploads")
    # Shorter token expiration for tests if needed
    JWT_ACCESS_TOKEN_EXPIRES_HOURS = 1


class ProductionConfig(BaseConfig):
    """Production environment configuration."""
    DEBUG = False
    TESTING = False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

    @classmethod
    def init_app(cls, app):
        assert cls.SQLALCHEMY_DATABASE_URI, "DATABASE_URL must be set in production"
        assert cls.SECRET_KEY != "default-insecure-secret-key-change-in-prod", (
            "SECRET_KEY must be properly configured in production"
        )


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
