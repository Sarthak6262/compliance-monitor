import os
import shutil
import tempfile
import pytest
from app import create_app
from app.extensions import db
from app.utils.db_seeder import seed_database
from app.models.user import User
from app.services.auth_service import AuthService


@pytest.fixture(scope="session")
def app():
    """Create and configure a clean Flask application for testing."""
    test_upload_dir = tempfile.mkdtemp()
    os.environ["FLASK_ENV"] = "testing"

    app = create_app("testing")
    app.config["UPLOAD_FOLDER"] = test_upload_dir
    app.config["TESTING"] = True

    with app.app_context():
        db.create_all()
        seed_database()
        yield app
        db.session.remove()
        db.drop_all()

    # Clean up test upload files
    if os.path.exists(test_upload_dir):
        shutil.rmtree(test_upload_dir, ignore_errors=True)


@pytest.fixture
def client(app):
    """Test client for making HTTP requests."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """CLI test runner."""
    return app.test_cli_runner()


@pytest.fixture
def admin_token(app):
    """Generate a valid JWT bearer token for the default admin user."""
    with app.app_context():
        admin = User.query.filter_by(username="admin").first()
        token, _ = AuthService.generate_token(admin)
        return token


@pytest.fixture
def admin_headers(admin_token):
    """HTTP headers containing Admin Bearer Authorization."""
    return {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }


@pytest.fixture
def hr_token(app):
    """Generate a valid JWT bearer token for the HR user."""
    with app.app_context():
        hr_user = User.query.filter_by(username="hr_officer").first()
        token, _ = AuthService.generate_token(hr_user)
        return token


@pytest.fixture
def hr_headers(hr_token):
    """HTTP headers containing HR Bearer Authorization."""
    return {
        "Authorization": f"Bearer {hr_token}",
        "Content-Type": "application/json"
    }


@pytest.fixture
def auth_headers(hr_headers):
    """Alias for hr_headers."""
    return hr_headers


@pytest.fixture
def sample_pdf_bytes():
    """Minimal valid PDF byte sequence."""
    return b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
