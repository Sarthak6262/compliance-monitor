from datetime import datetime, timezone, timedelta, date
from sqlalchemy import or_, and_, func
from app.extensions import db
from app.models.employee import Employee
from app.models.document_type import DocumentType
from app.models.employee_document import EmployeeDocument
from app.models.verification import DocumentVerification
from app.models.compliance import ComplianceRecord
from app.models.notification import Notification
from app.models.audit_log import AuditLog
from app.models.user import User


class BaseRepository:
    """Base generic repository for atomic operations."""

    @staticmethod
    def add(instance, commit=True):
        db.session.add(instance)
        if commit:
            db.session.commit()
        return instance

    @staticmethod
    def update(commit=True):
        if commit:
            db.session.commit()

    @staticmethod
    def delete(instance, commit=True):
        db.session.delete(instance)
        if commit:
            db.session.commit()

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()


class EmployeeRepository(BaseRepository):
    @staticmethod
    def get_by_id(emp_id):
        return Employee.query.filter_by(employee_id=emp_id).first()

    @staticmethod
    def get_by_pk(pk_id):
        return db.session.get(Employee, pk_id)

    @staticmethod
    def get_by_email(email):
        if not email:
            return None
        return Employee.query.filter(func.lower(Employee.email) == func.lower(email.strip())).first()

    @staticmethod
    def search(query=None, department=None, employment_status=None, page=1, per_page=20):
        stmt = Employee.query

        if query:
            q_term = f"%{query.strip()}%"
            stmt = stmt.filter(
                or_(
                    Employee.employee_id.ilike(q_term),
                    Employee.employee_name.ilike(q_term),
                    Employee.email.ilike(q_term)
                )
            )

        if department:
            stmt = stmt.filter(Employee.department.ilike(department.strip()))

        if employment_status:
            stmt = stmt.filter(Employee.employment_status == employment_status.strip().upper())

        stmt = stmt.order_by(Employee.created_date.desc())
        total = stmt.count()
        items = stmt.offset((page - 1) * per_page).limit(per_page).all()
        return items, total

    @staticmethod
    def get_all_active():
        return Employee.query.filter_by(employment_status="ACTIVE").all()


class DocumentTypeRepository(BaseRepository):
    @staticmethod
    def get_by_id(doc_type_id):
        return db.session.get(DocumentType, doc_type_id)

    @staticmethod
    def get_by_name(name):
        if not name:
            return None
        return DocumentType.query.filter(func.lower(DocumentType.document_name) == func.lower(name.strip())).first()

    @staticmethod
    def get_all(status="ACTIVE", mandatory_only=False):
        stmt = DocumentType.query
        if status:
            stmt = stmt.filter_by(status=status.upper())
        if mandatory_only:
            stmt = stmt.filter_by(mandatory=True)
        return stmt.order_by(DocumentType.document_name.asc()).all()

    @staticmethod
    def get_mandatory_types():
        return DocumentType.query.filter_by(mandatory=True, status="ACTIVE").all()


class DocumentRepository(BaseRepository):
    @staticmethod
    def get_by_id(doc_id):
        return db.session.get(EmployeeDocument, doc_id)

    @staticmethod
    def get_active_document(employee_id, document_type_id):
        return EmployeeDocument.query.filter_by(
            employee_id=employee_id,
            document_type_id=document_type_id,
            is_active=True
        ).first()

    @staticmethod
    def get_employee_documents(employee_id, status=None, active_only=True):
        stmt = EmployeeDocument.query.filter_by(employee_id=employee_id)
        if active_only:
            stmt = stmt.filter_by(is_active=True)
        if status:
            stmt = stmt.filter_by(verification_status=status.upper())
        return stmt.order_by(EmployeeDocument.submission_date.desc()).all()

    @staticmethod
    def get_all_documents(status=None, employee_id=None, document_type_id=None, query=None, active_only=True):
        stmt = EmployeeDocument.query
        if active_only:
            stmt = stmt.filter(EmployeeDocument.is_active.is_(True))
        if status:
            stmt = stmt.filter(EmployeeDocument.verification_status == status.upper())
        if employee_id:
            stmt = stmt.filter(EmployeeDocument.employee_id == employee_id)
        if document_type_id:
            stmt = stmt.filter(EmployeeDocument.document_type_id == int(document_type_id))
        if query:
            q_filter = f"%{query.strip()}%"
            stmt = stmt.filter(
                (EmployeeDocument.file_name.ilike(q_filter)) |
                (EmployeeDocument.employee_id.ilike(q_filter))
            )
        return stmt.order_by(EmployeeDocument.submission_date.desc()).all()

    @staticmethod
    def get_pending_verification(threshold_days=None):
        stmt = EmployeeDocument.query.filter(
            EmployeeDocument.is_active.is_(True),
            EmployeeDocument.verification_status.in_(["SUBMITTED", "UNDER_REVIEW"])
        )
        if threshold_days is not None and threshold_days > 0:
            cutoff = datetime.now(timezone.utc) - timedelta(days=threshold_days)
            stmt = stmt.filter(EmployeeDocument.submission_date <= cutoff)
        return stmt.order_by(EmployeeDocument.submission_date.asc()).all()

    @staticmethod
    def get_expired_documents(as_of_date=None):
        if as_of_date is None:
            as_of_date = date.today()
        return EmployeeDocument.query.filter(
            EmployeeDocument.is_active.is_(True),
            EmployeeDocument.expiry_date.isnot(None),
            EmployeeDocument.expiry_date < as_of_date,
            EmployeeDocument.verification_status != "EXPIRED"
        ).all()

    @staticmethod
    def get_expiring_documents(as_of_date=None, window_days=30):
        if as_of_date is None:
            as_of_date = date.today()
        future_limit = as_of_date + timedelta(days=window_days)
        return EmployeeDocument.query.filter(
            EmployeeDocument.is_active.is_(True),
            EmployeeDocument.expiry_date.isnot(None),
            EmployeeDocument.expiry_date >= as_of_date,
            EmployeeDocument.expiry_date <= future_limit,
            EmployeeDocument.verification_status.in_(["SUBMITTED", "UNDER_REVIEW", "VERIFIED"])
        ).all()


class ComplianceRepository(BaseRepository):
    @staticmethod
    def get_by_employee_id(emp_id):
        return ComplianceRecord.query.filter_by(employee_id=emp_id).first()

    @staticmethod
    def get_all_records():
        return ComplianceRecord.query.all()

    @staticmethod
    def get_records_by_risk(risk_classification):
        return ComplianceRecord.query.filter_by(risk_classification=risk_classification).all()


class NotificationRepository(BaseRepository):
    @staticmethod
    def get_active_notification(employee_id, notification_type, doc_id=None, doc_type_id=None):
        stmt = Notification.query.filter_by(
            employee_id=employee_id,
            notification_type=notification_type,
            status="UNREAD"
        )
        if doc_id is not None:
            stmt = stmt.filter_by(document_id=doc_id)
        if doc_type_id is not None:
            stmt = stmt.filter_by(document_type_id=doc_type_id)
        return stmt.first()

    @staticmethod
    def get_employee_notifications(employee_id, status=None, page=1, per_page=20):
        stmt = Notification.query.filter_by(employee_id=employee_id)
        if status:
            stmt = stmt.filter_by(status=status.upper())
        stmt = stmt.order_by(Notification.created_at.desc())
        total = stmt.count()
        items = stmt.offset((page - 1) * per_page).limit(per_page).all()
        return items, total

    @staticmethod
    def get_all_notifications(status=None, page=1, per_page=20):
        stmt = Notification.query
        if status:
            stmt = stmt.filter_by(status=status.upper())
        stmt = stmt.order_by(Notification.created_at.desc())
        total = stmt.count()
        items = stmt.offset((page - 1) * per_page).limit(per_page).all()
        return items, total


class AuditLogRepository(BaseRepository):
    @staticmethod
    def log(user_id, action, entity, entity_id, description, ip_address=None, commit=True):
        log_entry = AuditLog(
            user_id=str(user_id or "SYSTEM"),
            action=str(action),
            entity=str(entity),
            entity_id=str(entity_id),
            description=str(description),
            ip_address=ip_address
        )
        return BaseRepository.add(log_entry, commit=commit)

    @staticmethod
    def get_logs(entity=None, entity_id=None, page=1, per_page=20):
        stmt = AuditLog.query
        if entity:
            stmt = stmt.filter_by(entity=entity)
        if entity_id:
            stmt = stmt.filter_by(entity_id=str(entity_id))
        stmt = stmt.order_by(AuditLog.timestamp.desc())
        total = stmt.count()
        items = stmt.offset((page - 1) * per_page).limit(per_page).all()
        return items, total


class UserRepository(BaseRepository):
    @staticmethod
    def get_by_username(username):
        if not username:
            return None
        return User.query.filter(func.lower(User.username) == func.lower(username.strip())).first()

    @staticmethod
    def get_by_email(email):
        if not email:
            return None
        return User.query.filter(func.lower(User.email) == func.lower(email.strip())).first()

    @staticmethod
    def get_by_id(user_id):
        return db.session.get(User, user_id)
