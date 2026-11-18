from datetime import datetime, timezone
from app.extensions import db


class EmployeeDocument(db.Model):
    __tablename__ = "employee_documents"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    employee_id = db.Column(
        db.String(32),
        db.ForeignKey("employees.employee_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    document_type_id = db.Column(
        db.Integer,
        db.ForeignKey("document_types.id", ondelete="RESTRICT"),
        nullable=False,
        index=True
    )
    file_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)  # Safe relative path, e.g. EMP1001/uuid.pdf
    file_extension = db.Column(db.String(10), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)  # in bytes
    submission_date = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )
    expiry_date = db.Column(db.Date, nullable=True, index=True)
    verification_status = db.Column(
        db.String(20),
        default="SUBMITTED",
        nullable=False,
        index=True
    )  # NOT_SUBMITTED, SUBMITTED, UNDER_REVIEW, VERIFIED, REJECTED, EXPIRED
    version = db.Column(db.Integer, default=1, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False, index=True)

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
    verifications = db.relationship(
        "DocumentVerification",
        backref="document",
        lazy="dynamic",
        cascade="all, delete-orphan",
        order_by="desc(DocumentVerification.verified_at)"
    )

    def to_dict(self, include_employee=False):
        """
        Convert to dictionary. Never exposes host absolute file system paths.
        """
        doc_dict = {
            "id": self.id,
            "employee_id": self.employee_id,
            "document_type_id": self.document_type_id,
            "document_type_name": self.document_type.document_name if self.document_type else None,
            "is_mandatory": self.document_type.mandatory if self.document_type else False,
            "file_name": self.file_name,
            "file_extension": self.file_extension,
            "file_size": self.file_size,
            "submission_date": self.submission_date.isoformat() if self.submission_date else None,
            "expiry_date": self.expiry_date.isoformat() if self.expiry_date else None,
            "verification_status": self.verification_status,
            "version": self.version,
            "is_active": self.is_active,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "updated_date": self.updated_date.isoformat() if self.updated_date else None,
        }
        if include_employee and self.employee:
            doc_dict["employee_name"] = self.employee.employee_name
            doc_dict["department"] = self.employee.department

        return doc_dict

    def __repr__(self):
        return f"<EmployeeDocument {self.id} (Emp={self.employee_id}, Type={self.document_type_id}, Status={self.verification_status})>"
