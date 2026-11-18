from datetime import datetime, timezone
from app.extensions import db


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    employee_id = db.Column(
        db.String(32),
        db.ForeignKey("employees.employee_id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    document_id = db.Column(
        db.Integer,
        db.ForeignKey("employee_documents.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    document_type_id = db.Column(
        db.Integer,
        db.ForeignKey("document_types.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    notification_type = db.Column(
        db.String(50),
        nullable=False,
        index=True
    )  # MISSING_DOCUMENT, EXPIRED_DOCUMENT, EXPIRING_DOCUMENT, REJECTED_DOCUMENT, PENDING_VERIFICATION
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    action_required = db.Column(db.Text, nullable=False)
    status = db.Column(
        db.String(20),
        default="UNREAD",
        nullable=False,
        index=True
    )  # UNREAD, READ, DISMISSED
    due_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )
    read_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "document_id": self.document_id,
            "document_type_id": self.document_type_id,
            "notification_type": self.notification_type,
            "title": self.title,
            "message": self.message,
            "action_required": self.action_required,
            "status": self.status,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "read_at": self.read_at.isoformat() if self.read_at else None,
        }

    def __repr__(self):
        return f"<Notification {self.id} emp={self.employee_id} type={self.notification_type} status={self.status}>"
