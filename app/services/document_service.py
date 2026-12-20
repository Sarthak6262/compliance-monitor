import os
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from flask import current_app
from app.extensions import db
from app.models.document_type import DocumentType
from app.models.employee_document import EmployeeDocument
from app.repositories.database_repository import (
    EmployeeRepository,
    DocumentTypeRepository,
    DocumentRepository,
    AuditLogRepository
)
from app.services.compliance_service import ComplianceService
from app.utils.file_handler import save_employee_file, FileValidationError
from app.utils.validators import validate_required_fields, validate_date


class DocumentService:
    """Service handling Document Types and Employee Document Submissions."""

    # =========================================================================
    # DOCUMENT TYPE MASTER (Module 2)
    # =========================================================================

    @staticmethod
    def create_document_type(data, actor_id="SYSTEM"):
        """Create a new document type in the master registry."""
        is_valid, missing = validate_required_fields(data, ["document_name"])
        if not is_valid:
            return None, f"Missing required fields: {', '.join(missing)}"

        doc_name = data["document_name"].strip()
        if DocumentTypeRepository.get_by_name(doc_name):
            return None, f"Document type '{doc_name}' already exists."

        validity_period = int(data.get("validity_period", 0))
        if validity_period < 0:
            return None, "Validity period cannot be negative."

        doc_type = DocumentType(
            document_name=doc_name,
            mandatory=bool(data.get("mandatory", False)),
            validity_period=validity_period,
            applicable_to=data.get("applicable_to", "ALL").strip().upper(),
            status=data.get("status", "ACTIVE").strip().upper()
        )
        db.session.add(doc_type)
        db.session.commit()

        AuditLogRepository.log(
            user_id=actor_id,
            action="DOCUMENT_TYPE_CREATED",
            entity="DocumentType",
            entity_id=doc_type.id,
            description=f"Created document type: {doc_name} (Mandatory={doc_type.mandatory})"
        )

        return doc_type, None

    @staticmethod
    def update_document_type(doc_type_id, data, actor_id="SYSTEM"):
        """Update an existing document type."""
        doc_type = DocumentTypeRepository.get_by_id(doc_type_id)
        if not doc_type:
            return None, f"Document type with ID {doc_type_id} not found."

        if "document_name" in data and data["document_name"].strip():
            new_name = data["document_name"].strip()
            existing = DocumentTypeRepository.get_by_name(new_name)
            if existing and existing.id != doc_type.id:
                return None, f"A document type named '{new_name}' already exists."
            doc_type.document_name = new_name

        if "mandatory" in data:
            doc_type.mandatory = bool(data["mandatory"])

        if "validity_period" in data:
            period = int(data["validity_period"])
            if period < 0:
                return None, "Validity period cannot be negative."
            doc_type.validity_period = period

        if "applicable_to" in data and data["applicable_to"].strip():
            doc_type.applicable_to = data["applicable_to"].strip().upper()

        if "status" in data and data["status"].strip():
            new_status = data["status"].strip().upper()
            if new_status not in ("ACTIVE", "INACTIVE"):
                return None, "Status must be ACTIVE or INACTIVE."
            doc_type.status = new_status

        db.session.commit()

        AuditLogRepository.log(
            user_id=actor_id,
            action="DOCUMENT_TYPE_UPDATED",
            entity="DocumentType",
            entity_id=doc_type.id,
            description=f"Updated document type: {doc_type.document_name}"
        )

        return doc_type, None

    @staticmethod
    def get_document_types(status="ACTIVE", mandatory_only=False, query=None):
        """Retrieve document types with optional filters."""
        stmt = DocumentType.query
        if status:
            stmt = stmt.filter_by(status=status.upper())
        if mandatory_only:
            stmt = stmt.filter_by(mandatory=True)
        if query:
            stmt = stmt.filter(DocumentType.document_name.ilike(f"%{query.strip()}%"))

        return [dt.to_dict() for dt in stmt.order_by(DocumentType.document_name.asc()).all()]

    @staticmethod
    def get_document_type_by_id(doc_type_id):
        """Retrieve single document type by ID."""
        doc_type = DocumentTypeRepository.get_by_id(doc_type_id)
        return doc_type.to_dict() if doc_type else None

    # =========================================================================
    # EMPLOYEE DOCUMENT SUBMISSION (Module 3)
    # =========================================================================

    @staticmethod
    def submit_document(employee_id, document_type_id, file_storage, expiry_date_str=None, actor_id="SYSTEM", ip_address=None):
        """
        Secure document submission for an employee:
        - Validates employee and document type
        - Enforces single active submission; increments version on resubmission
        - Performs secure file validation and storage
        - Sets verification status to SUBMITTED
        - Recalculates employee compliance
        - Logs audit trail
        """
        emp = EmployeeRepository.get_by_id(employee_id)
        if not emp:
            return None, f"Employee '{employee_id}' not found."

        try:
            doc_type_id = int(document_type_id)
        except (ValueError, TypeError):
            return None, "Invalid document_type_id."

        doc_type = DocumentTypeRepository.get_by_id(doc_type_id)
        if not doc_type or doc_type.status != "ACTIVE":
            return None, "Document type is not found or is inactive."

        # Check existing active submission for this type
        existing_doc = DocumentRepository.get_active_document(emp.employee_id, doc_type.id)
        new_version = 1
        if existing_doc:
            # If already verified and not expired, prevent duplicate submission
            if existing_doc.verification_status == "VERIFIED":
                if existing_doc.expiry_date and existing_doc.expiry_date < date.today():
                    # Expired document renewal allowed
                    existing_doc.is_active = False
                    new_version = existing_doc.version + 1
                else:
                    return None, f"Document '{doc_type.document_name}' is already verified for this employee."
            elif existing_doc.verification_status in ("SUBMITTED", "UNDER_REVIEW"):
                return None, f"A submission for '{doc_type.document_name}' is currently pending verification."
            elif existing_doc.verification_status in ("REJECTED", "EXPIRED"):
                # Supersede rejected or expired document
                existing_doc.is_active = False
                new_version = existing_doc.version + 1

        # Calculate or parse expiry date
        computed_expiry_date = None
        if expiry_date_str:
            valid_date, parsed = validate_date(expiry_date_str, "expiry_date")
            if not valid_date:
                return None, parsed
            computed_expiry_date = parsed
        elif doc_type.validity_period > 0:
            computed_expiry_date = date.today() + timedelta(days=doc_type.validity_period)

        # Save file securely
        upload_root = current_app.config.get("UPLOAD_FOLDER")
        max_size = current_app.config.get("MAX_CONTENT_LENGTH", 16 * 1024 * 1024)

        try:
            file_meta = save_employee_file(
                file_storage=file_storage,
                base_upload_dir=upload_root,
                employee_id=emp.employee_id,
                max_size_bytes=max_size
            )
        except FileValidationError as fve:
            return None, str(fve)
        except Exception as err:
            return None, f"Failed to save uploaded file: {str(err)}"

        doc_record = EmployeeDocument(
            employee_id=emp.employee_id,
            document_type_id=doc_type.id,
            file_name=file_meta["original_filename"],
            file_path=file_meta["relative_path"],
            file_extension=file_meta["file_extension"],
            file_size=file_meta["file_size"],
            expiry_date=computed_expiry_date,
            verification_status="SUBMITTED",
            version=new_version,
            is_active=True
        )

        db.session.add(doc_record)
        db.session.flush()

        # Recalculate compliance
        ComplianceService.calculate_employee_compliance(emp.employee_id, auto_commit=False)

        # Audit log
        AuditLogRepository.log(
            user_id=actor_id,
            action="DOCUMENT_UPLOADED",
            entity="EmployeeDocument",
            entity_id=doc_record.id,
            description=f"{emp.employee_id} - Document Uploaded ({doc_type.document_name}) v{new_version}",
            ip_address=ip_address,
            commit=False
        )

        db.session.commit()
        return doc_record, None

    @staticmethod
    def get_employee_documents(employee_id, status=None, active_only=True):
        """Retrieve all documents for a specific employee."""
        emp = EmployeeRepository.get_by_id(employee_id)
        if not emp:
            return None, f"Employee '{employee_id}' not found."

        docs = DocumentRepository.get_employee_documents(
            employee_id=emp.employee_id,
            status=status,
            active_only=active_only
        )
        return [d.to_dict() for d in docs], None

    @staticmethod
    def get_all_documents(status=None, employee_id=None, document_type_id=None, query=None, active_only=True):
        """Retrieve all active documents with optional status, employee, or text search."""
        docs = DocumentRepository.get_all_documents(
            status=status,
            employee_id=employee_id,
            document_type_id=document_type_id,
            query=query,
            active_only=active_only
        )
        return [d.to_dict() for d in docs]

    @staticmethod
    def get_document_details(document_id):
        """Retrieve full document details with verification history."""
        doc = DocumentRepository.get_by_id(document_id)
        if not doc:
            return None

        data = doc.to_dict(include_employee=True)
        history = [v.to_dict() for v in doc.verifications.all()]
        data["verification_history"] = history
        return data

    @staticmethod
    def get_physical_file_path(document_id):
        """
        Locate and verify physical file on disk safely without exposing to client.
        Returns absolute Path or None.
        """
        doc = DocumentRepository.get_by_id(document_id)
        if not doc or not doc.file_path:
            return None, "Document record not found."

        upload_root = Path(current_app.config.get("UPLOAD_FOLDER")).resolve()
        file_path = (upload_root / doc.file_path).resolve()

        # Verify confinement
        if not str(file_path).startswith(str(upload_root)):
            return None, "File path security violation."

        if not file_path.exists():
            return None, "Physical file does not exist on disk."

        return file_path, None
