from datetime import datetime, timezone
from app.extensions import db


class DocumentVerification(db.Model):
    __tablename__ = "document_verifications"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    document_id = db.Column(
        db.Integer,
        db.ForeignKey("employee_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    action = db.Column(
        db.String(30),
        nullable=False,
        index=True
    )  # REVIEW_STARTED, VERIFIED, REJECTED
    rejection_reason = db.Column(db.Text, nullable=True)
    reviewer_id = db.Column(db.String(50), nullable=False, index=True)
    reviewer_role = db.Column(db.String(30), default="HR", nullable=False)
    comments = db.Column(db.Text, nullable=True)
    verified_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )

    def to_dict(self):
        return {
            "id": self.id,
            "document_id": self.document_id,
            "action": self.action,
            "rejection_reason": self.rejection_reason,
            "reviewer_id": self.reviewer_id,
            "reviewer_role": self.reviewer_role,
            "comments": self.comments,
            "verified_at": self.verified_at.isoformat() if self.verified_at else None,
        }

    def __repr__(self):
        return f"<DocumentVerification doc={self.document_id} action={self.action} by={self.reviewer_id}>"
