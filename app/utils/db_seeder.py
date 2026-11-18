from app.extensions import db
from app.models.document_type import DocumentType
from app.models.user import User

DEFAULT_DOCUMENT_TYPES = [
    {
        "document_name": "Aadhaar / Identity Proof",
        "mandatory": True,
        "validity_period": 0,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
    {
        "document_name": "PAN",
        "mandatory": True,
        "validity_period": 0,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
    {
        "document_name": "Educational Certificate",
        "mandatory": True,
        "validity_period": 0,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
    {
        "document_name": "Experience Letter",
        "mandatory": False,
        "validity_period": 0,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
    {
        "document_name": "Employment Agreement",
        "mandatory": True,
        "validity_period": 0,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
    {
        "document_name": "Bank Proof",
        "mandatory": True,
        "validity_period": 0,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
    {
        "document_name": "Address Proof",
        "mandatory": True,
        "validity_period": 365,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
    {
        "document_name": "Background Verification",
        "mandatory": True,
        "validity_period": 730,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
    {
        "document_name": "Tax Declaration",
        "mandatory": True,
        "validity_period": 365,
        "applicable_to": "ALL",
        "status": "ACTIVE"
    },
]


def seed_database():
    """Seed initial master document types and default administrative user."""
    # 1. Seed Document Types
    for doc in DEFAULT_DOCUMENT_TYPES:
        existing = DocumentType.query.filter_by(document_name=doc["document_name"]).first()
        if not existing:
            new_type = DocumentType(**doc)
            db.session.add(new_type)

    # 2. Seed Default Admin User
    admin = User.query.filter_by(username="admin").first()
    if not admin:
        admin = User(
            username="admin",
            email="admin@enterprise.com",
            role="ADMIN"
        )
        admin.set_password("AdminPassword123!")
        db.session.add(admin)

    # 3. Seed Default HR User
    hr_user = User.query.filter_by(username="hr_officer").first()
    if not hr_user:
        hr_user = User(
            username="hr_officer",
            email="hr@enterprise.com",
            role="HR"
        )
        hr_user.set_password("HROfficer123!")
        db.session.add(hr_user)

    db.session.commit()
