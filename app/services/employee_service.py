from datetime import date
from flask import current_app
from app.extensions import db
from app.models.employee import Employee
from app.repositories.database_repository import (
    EmployeeRepository,
    ComplianceRepository,
    DocumentRepository,
    AuditLogRepository
)
from app.services.compliance_service import ComplianceService
from app.utils.file_handler import ensure_employee_directory
from app.utils.validators import (
    validate_required_fields,
    validate_email,
    validate_employee_id,
    validate_date,
    validate_employment_status
)


class EmployeeService:
    """Business logic for Employee lifecycle management."""

    @staticmethod
    def create_employee(data, actor_id="SYSTEM", ip_address=None):
        """
        Register a new employee:
        - Validates fields, formats, and uniqueness
        - Creates employee-specific document directory
        - Computes baseline compliance record
        - Records audit log
        """
        required_fields = ["employee_id", "employee_name", "email", "department", "designation", "joining_date"]
        is_valid, missing = validate_required_fields(data, required_fields)
        if not is_valid:
            return None, f"Missing required fields: {', '.join(missing)}"

        emp_id = data["employee_id"].strip()
        if not validate_employee_id(emp_id):
            return None, "Invalid Employee ID format. Must be 3-20 alphanumeric characters, hyphens, or underscores."

        # Duplicate ID check
        if EmployeeRepository.get_by_id(emp_id):
            return None, f"An employee with ID '{emp_id}' already exists."

        # Email check
        email = data["email"].strip().lower()
        if not validate_email(email):
            return None, "Invalid email address format."

        if EmployeeRepository.get_by_email(email):
            return None, f"An employee with email '{email}' already exists."

        # Joining Date
        valid_date, joining_date_or_err = validate_date(data["joining_date"], "joining_date")
        if not valid_date:
            return None, joining_date_or_err

        # Employment Status
        status = data.get("employment_status", "ACTIVE").strip().upper()
        if not validate_employment_status(status):
            return None, f"Invalid employment status '{status}'. Allowed: ACTIVE, INACTIVE, PROBATION, TERMINATED, ON_LEAVE"

        # Create record
        employee = Employee(
            employee_id=emp_id,
            employee_name=data["employee_name"].strip(),
            email=email,
            department=data["department"].strip(),
            designation=data["designation"].strip(),
            joining_date=joining_date_or_err,
            employment_status=status,
            location=data.get("location", "").strip() or None,
            manager=data.get("manager", "").strip() or None
        )

        db.session.add(employee)
        db.session.flush()

        # Generate employee-specific storage folder
        upload_root = current_app.config.get("UPLOAD_FOLDER")
        try:
            ensure_employee_directory(upload_root, emp_id)
        except Exception as e:
            db.session.rollback()
            return None, f"Failed to initialize employee document directory: {str(e)}"

        # Compute initial baseline compliance
        ComplianceService.calculate_employee_compliance(emp_id, auto_commit=False)

        # Audit log
        AuditLogRepository.log(
            user_id=actor_id,
            action="EMPLOYEE_CREATED",
            entity="Employee",
            entity_id=emp_id,
            description=f"{emp_id} - Employee Created ({employee.employee_name})",
            ip_address=ip_address,
            commit=False
        )

        db.session.commit()
        return employee, None

    @staticmethod
    def update_employee(emp_id, data, actor_id="SYSTEM", ip_address=None):
        """Update an existing employee's details."""
        employee = EmployeeRepository.get_by_id(emp_id)
        if not employee:
            return None, f"Employee '{emp_id}' not found."

        if "employee_id" in data and data["employee_id"] != emp_id:
            return None, "Modifying Employee ID is strictly prohibited."

        # Email update check
        if "email" in data:
            new_email = data["email"].strip().lower()
            if not validate_email(new_email):
                return None, "Invalid email format."
            existing = EmployeeRepository.get_by_email(new_email)
            if existing and existing.employee_id != emp_id:
                return None, f"Email '{new_email}' is already in use by employee {existing.employee_id}."
            employee.email = new_email

        if "employee_name" in data and data["employee_name"].strip():
            employee.employee_name = data["employee_name"].strip()

        if "department" in data and data["department"].strip():
            employee.department = data["department"].strip()

        if "designation" in data and data["designation"].strip():
            employee.designation = data["designation"].strip()

        if "location" in data:
            employee.location = data["location"].strip() or None

        if "manager" in data:
            employee.manager = data["manager"].strip() or None

        if "joining_date" in data:
            valid_date, parsed_date = validate_date(data["joining_date"], "joining_date")
            if not valid_date:
                return None, parsed_date
            employee.joining_date = parsed_date

        if "employment_status" in data:
            new_status = data["employment_status"].strip().upper()
            if not validate_employment_status(new_status):
                return None, f"Invalid employment status '{new_status}'."
            employee.employment_status = new_status

        # Recalculate compliance in case employment status or department changed
        ComplianceService.calculate_employee_compliance(emp_id, auto_commit=False)

        AuditLogRepository.log(
            user_id=actor_id,
            action="EMPLOYEE_UPDATED",
            entity="Employee",
            entity_id=emp_id,
            description=f"{emp_id} - Employee Details Updated",
            ip_address=ip_address,
            commit=False
        )

        db.session.commit()
        return employee, None

    @staticmethod
    def get_employee(emp_id, include_documents=False):
        """Retrieve employee with compliance summary and document counts."""
        employee = EmployeeRepository.get_by_id(emp_id)
        if not employee:
            return None

        result = employee.to_dict()
        comp = ComplianceRepository.get_by_employee_id(emp_id)
        result["compliance"] = comp.to_dict() if comp else None

        docs = DocumentRepository.get_employee_documents(emp_id)
        result["documents_count"] = len(docs)
        if include_documents:
            result["documents"] = [d.to_dict() for d in docs]

        return result

    @staticmethod
    def list_employees(query=None, department=None, employment_status=None, page=1, per_page=20):
        """Search and filter employees with pagination."""
        items, total = EmployeeRepository.search(
            query=query,
            department=department,
            employment_status=employment_status,
            page=page,
            per_page=per_page
        )
        data = []
        for emp in items:
            emp_dict = emp.to_dict()
            comp = ComplianceRepository.get_by_employee_id(emp.employee_id)
            emp_dict["compliance"] = comp.to_dict() if comp else None
            data.append(emp_dict)
        return data, total

    @staticmethod
    def set_employee_status(emp_id, new_status, actor_id="SYSTEM", ip_address=None):
        """Activate or deactivate an employee."""
        status = new_status.strip().upper()
        if not validate_employment_status(status):
            return None, f"Invalid status '{status}'."

        employee = EmployeeRepository.get_by_id(emp_id)
        if not employee:
            return None, f"Employee '{emp_id}' not found."

        employee.employment_status = status
        ComplianceService.calculate_employee_compliance(emp_id, auto_commit=False)

        AuditLogRepository.log(
            user_id=actor_id,
            action="EMPLOYEE_STATUS_CHANGED",
            entity="Employee",
            entity_id=emp_id,
            description=f"{emp_id} - Employment Status Changed to {status}",
            ip_address=ip_address,
            commit=False
        )

        db.session.commit()
        return employee, None
