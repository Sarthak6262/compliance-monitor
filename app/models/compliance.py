import json
from datetime import datetime, timezone
from app.extensions import db


class ComplianceRecord(db.Model):
    __tablename__ = "compliance_records"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    employee_id = db.Column(
        db.String(32),
        db.ForeignKey("employees.employee_id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    compliance_score = db.Column(db.Float, default=0.0, nullable=False, index=True)
    risk_classification = db.Column(
        db.String(30),
        default="High Risk",
        nullable=False,
        index=True
    )  # Fully Compliant, Partially Compliant, High Risk
    total_mandatory_docs = db.Column(db.Integer, default=0, nullable=False)
    verified_mandatory_docs = db.Column(db.Integer, default=0, nullable=False)
    missing_docs_count = db.Column(db.Integer, default=0, nullable=False)
    expired_docs_count = db.Column(db.Integer, default=0, nullable=False)
    expiring_docs_count = db.Column(db.Integer, default=0, nullable=False)
    rejected_docs_count = db.Column(db.Integer, default=0, nullable=False)
    _non_compliance_reasons = db.Column("non_compliance_reasons", db.Text, nullable=True)
    last_calculated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )

    @property
    def non_compliance_reasons(self):
        if not self._non_compliance_reasons:
            return []
        try:
            return json.loads(self._non_compliance_reasons)
        except (ValueError, TypeError):
            return [self._non_compliance_reasons]

    @non_compliance_reasons.setter
    def non_compliance_reasons(self, value):
        if value is None:
            self._non_compliance_reasons = json.dumps([])
        elif isinstance(value, (list, dict)):
            self._non_compliance_reasons = json.dumps(value)
        else:
            self._non_compliance_reasons = json.dumps([str(value)])

    def to_dict(self):
        return {
            "id": self.id,
            "employee_id": self.employee_id,
            "compliance_score": round(self.compliance_score, 2),
            "risk_classification": self.risk_classification,
            "total_mandatory_docs": self.total_mandatory_docs,
            "verified_mandatory_docs": self.verified_mandatory_docs,
            "missing_docs_count": self.missing_docs_count,
            "expired_docs_count": self.expired_docs_count,
            "expiring_docs_count": self.expiring_docs_count,
            "rejected_docs_count": self.rejected_docs_count,
            "non_compliance_reasons": self.non_compliance_reasons,
            "last_calculated_at": self.last_calculated_at.isoformat() if self.last_calculated_at else None,
        }

    def __repr__(self):
        return f"<ComplianceRecord emp={self.employee_id} score={self.compliance_score}% class={self.risk_classification}>"
