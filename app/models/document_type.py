from datetime import datetime, timezone
from app.extensions import db


class DocumentType(db.Model):
    __tablename__ = "document_types"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    document_name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    mandatory = db.Column(db.Boolean, default=False, nullable=False, index=True)
    validity_period = db.Column(db.Integer, default=0, nullable=False)  # in days (0 = no expiry / permanent)
    applicable_to = db.Column(db.String(50), default="ALL", nullable=False)  # ALL, FULL_TIME, CONTRACTOR, etc.
    status = db.Column(db.String(20), default="ACTIVE", nullable=False, index=True)  # ACTIVE, INACTIVE
    created_date = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    updated_date = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    employee_documents = db.relationship(
        "EmployeeDocument",
        backref="document_type",
        lazy="dynamic",
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "document_name": self.document_name,
            "mandatory": self.mandatory,
            "validity_period": self.validity_period,
            "applicable_to": self.applicable_to,
            "status": self.status,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "updated_date": self.updated_date.isoformat() if self.updated_date else None,
        }

    def __repr__(self):
        return f"<DocumentType {self.id} - {self.document_name} (Mandatory={self.mandatory})>"
