from datetime import datetime, timezone
from app.extensions import db


class Employee(db.Model):
    __tablename__ = "employees"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    employee_id = db.Column(db.String(32), unique=True, nullable=False, index=True)
    employee_name = db.Column(db.String(100), nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    department = db.Column(db.String(50), nullable=False, index=True)
    designation = db.Column(db.String(50), nullable=False)
    joining_date = db.Column(db.Date, nullable=False)
    employment_status = db.Column(db.String(20), default="ACTIVE", nullable=False, index=True)
    location = db.Column(db.String(100), nullable=True)
    manager = db.Column(db.String(100), nullable=True)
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
    documents = db.relationship(
        "EmployeeDocument",
        backref="employee",
        lazy="dynamic",
        cascade="all, delete-orphan",
        order_by="desc(EmployeeDocument.submission_date)"
    )
    compliance_record = db.relationship(
        "ComplianceRecord",
        backref="employee",
        uselist=False,
        cascade="all, delete-orphan"
    )
    notifications = db.relationship(
        "Notification",
        backref="employee",
        lazy="dynamic",
        cascade="all, delete-orphan",
        order_by="desc(Notification.created_at)"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "employee_name": self.employee_name,
            "email": self.email,
            "department": self.department,
            "designation": self.designation,
            "joining_date": self.joining_date.isoformat() if self.joining_date else None,
            "employment_status": self.employment_status,
            "location": self.location,
            "manager": self.manager,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "updated_date": self.updated_date.isoformat() if self.updated_date else None,
        }

    def __repr__(self):
        return f"<Employee {self.employee_id} - {self.employee_name}>"
