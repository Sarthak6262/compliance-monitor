import os
from pathlib import Path
from datetime import date, datetime, timezone, timedelta
import uuid

from app.extensions import db
from app.models.document_type import DocumentType
from app.models.user import User
from app.models.employee import Employee
from app.models.employee_document import EmployeeDocument
from app.models.verification import DocumentVerification
from app.services.compliance_service import ComplianceService
from app.services.notification_service import NotificationService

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


def clean_doc_filename(name):
    import re
    return re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_").lower() + ".pdf"


def create_sample_physical_file(employee_id, original_name):
    """Create a minimal valid mock PDF file on disk for realistic previews."""
    docs_dir = Path("documents").resolve()
    emp_dir = docs_dir / employee_id
    emp_dir.mkdir(parents=True, exist_ok=True)

    stored_name = f"{uuid.uuid4()}_{original_name}"
    file_path = emp_dir / stored_name

    # Standard valid minimal PDF structure
    minimal_pdf_content = (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >>\nendobj\n"
        b"xref\n0 4\n0000000000 65535 f \n0000000010 00000 n \n0000000060 00000 n \n0000000117 00000 n \n"
        b"trailer\n<< /Size 4 /Root 1 0 R >>\nstartxref\n185\n%%EOF"
    )

    with open(file_path, "wb") as f:
        f.write(minimal_pdf_content)

    relative_path = f"{employee_id}/{stored_name}"
    return relative_path, len(minimal_pdf_content)


def seed_demo_workforce():
    """
    Seed realistic enterprise demo workforce data with diverse compliance profiles:
    - EMP-1001: Rajesh Sharma (Engineering) -> Fully Compliant (100%)
    - EMP-1002: Priya Patel (Product) -> Expiring Soon (30-day window)
    - EMP-1003: Vikram Singh (Sales) -> High Risk (Expired file + Missing mandatory)
    - EMP-1004: Ananya Verma (HR) -> Pending Review (In HR Queue)
    - EMP-1005: Rohan Mehta (Finance) -> Non-compliant / Missing
    - EMP-1006: Sneha Reddy (Operations) -> Fully Compliant (100%)
    """
    seed_database()

    doc_types = {dt.document_name: dt for dt in DocumentType.query.all()}
    today = date.today()

    demo_employees = [
        {
            "employee_id": "EMP-1001",
            "employee_name": "Rajesh Sharma",
            "email": "rajesh.sharma@enterprise.com",
            "department": "Engineering",
            "designation": "Principal Software Engineer",
            "joining_date": today - timedelta(days=500),
            "employment_status": "ACTIVE",
            "location": "Bengaluru",
            "manager": "CTO Office"
        },
        {
            "employee_id": "EMP-1002",
            "employee_name": "Priya Patel",
            "email": "priya.patel@enterprise.com",
            "department": "Product",
            "designation": "Lead Product Manager",
            "joining_date": today - timedelta(days=300),
            "employment_status": "ACTIVE",
            "location": "Mumbai",
            "manager": "Head of Product"
        },
        {
            "employee_id": "EMP-1003",
            "employee_name": "Vikram Singh",
            "email": "vikram.singh@enterprise.com",
            "department": "Sales",
            "designation": "Enterprise Sales Director",
            "joining_date": today - timedelta(days=200),
            "employment_status": "ACTIVE",
            "location": "Delhi NCR",
            "manager": "VP Sales"
        },
        {
            "employee_id": "EMP-1004",
            "employee_name": "Ananya Verma",
            "email": "ananya.verma@enterprise.com",
            "department": "Human Resources",
            "designation": "Senior HR Specialist",
            "joining_date": today - timedelta(days=45),
            "employment_status": "PROBATION",
            "location": "Hyderabad",
            "manager": "CHRO"
        },
        {
            "employee_id": "EMP-1005",
            "employee_name": "Rohan Mehta",
            "email": "rohan.mehta@enterprise.com",
            "department": "Finance",
            "designation": "Senior Financial Analyst",
            "joining_date": today - timedelta(days=15),
            "employment_status": "ACTIVE",
            "location": "Pune",
            "manager": "CFO"
        },
        {
            "employee_id": "EMP-1006",
            "employee_name": "Sneha Reddy",
            "email": "sneha.reddy@enterprise.com",
            "department": "Operations",
            "designation": "Operations Lead",
            "joining_date": today - timedelta(days=400),
            "employment_status": "ACTIVE",
            "location": "Chennai",
            "manager": "COO"
        }
    ]

    for emp_data in demo_employees:
        existing = Employee.query.filter_by(employee_id=emp_data["employee_id"]).first()
        if not existing:
            emp = Employee(**emp_data)
            db.session.add(emp)

    db.session.commit()

    # Seed Documents for each employee according to designated compliance tier:
    # 1. EMP-1001: All mandatory documents uploaded & verified (100% compliant)
    emp1 = Employee.query.filter_by(employee_id="EMP-1001").first()
    if emp1 and not emp1.documents.count():
        for dt_name in ["Aadhaar / Identity Proof", "PAN", "Educational Certificate", "Employment Agreement", "Bank Proof", "Address Proof", "Background Verification", "Tax Declaration"]:
            dt = doc_types.get(dt_name)
            if dt:
                cname = clean_doc_filename(dt_name)
                rel_path, fsize = create_sample_physical_file(emp1.employee_id, cname)
                exp_date = today + timedelta(days=365) if dt.validity_period > 0 else None
                doc = EmployeeDocument(
                    employee_id=emp1.employee_id,
                    document_type_id=dt.id,
                    file_path=rel_path,
                    file_name=cname,
                    file_extension="pdf",
                    file_size=fsize,
                    submission_date=datetime.now(timezone.utc) - timedelta(days=60),
                    expiry_date=exp_date,
                    verification_status="VERIFIED",
                    version=1,
                    is_active=True
                )
                db.session.add(doc)
                db.session.flush()
                # Add verification log
                ver = DocumentVerification(
                    document_id=doc.id,
                    action="VERIFIED",
                    reviewer_id="hr_officer",
                    reviewer_role="HR",
                    comments="Verified against official records.",
                    verified_at=datetime.now(timezone.utc) - timedelta(days=58)
                )
                db.session.add(ver)

    # 2. EMP-1002: Priya Patel - Has document expiring in 20 days
    emp2 = Employee.query.filter_by(employee_id="EMP-1002").first()
    if emp2 and not emp2.documents.count():
        for dt_name in ["Aadhaar / Identity Proof", "PAN", "Employment Agreement", "Bank Proof"]:
            dt = doc_types.get(dt_name)
            if dt:
                cname = clean_doc_filename(dt_name)
                rel_path, fsize = create_sample_physical_file(emp2.employee_id, cname)
                doc = EmployeeDocument(
                    employee_id=emp2.employee_id,
                    document_type_id=dt.id,
                    file_path=rel_path,
                    file_name=cname,
                    file_extension="pdf",
                    file_size=fsize,
                    submission_date=datetime.now(timezone.utc) - timedelta(days=40),
                    verification_status="VERIFIED",
                    version=1,
                    is_active=True
                )
                db.session.add(doc)
        # Add Address Proof expiring in 20 days
        dt_addr = doc_types.get("Address Proof")
        if dt_addr:
            rel_path, fsize = create_sample_physical_file(emp2.employee_id, "utility_bill.pdf")
            doc = EmployeeDocument(
                employee_id=emp2.employee_id,
                document_type_id=dt_addr.id,
                file_path=rel_path,
                file_name="utility_bill.pdf",
                file_extension="pdf",
                file_size=fsize,
                submission_date=datetime.now(timezone.utc) - timedelta(days=345),
                expiry_date=today + timedelta(days=20),
                verification_status="VERIFIED",
                version=1,
                is_active=True
            )
            db.session.add(doc)

    # 3. EMP-1003: Vikram Singh - Expired Document & Missing
    emp3 = Employee.query.filter_by(employee_id="EMP-1003").first()
    if emp3 and not emp3.documents.count():
        dt_pan = doc_types.get("PAN")
        if dt_pan:
            rel_path, fsize = create_sample_physical_file(emp3.employee_id, "pan_card.pdf")
            doc = EmployeeDocument(
                employee_id=emp3.employee_id,
                document_type_id=dt_pan.id,
                file_path=rel_path,
                file_name="pan_card.pdf",
                file_extension="pdf",
                file_size=fsize,
                submission_date=datetime.now(timezone.utc) - timedelta(days=100),
                verification_status="VERIFIED",
                version=1,
                is_active=True
            )
            db.session.add(doc)
        dt_tax = doc_types.get("Tax Declaration")
        if dt_tax:
            rel_path, fsize = create_sample_physical_file(emp3.employee_id, "tax_declaration_previous.pdf")
            doc = EmployeeDocument(
                employee_id=emp3.employee_id,
                document_type_id=dt_tax.id,
                file_path=rel_path,
                file_name="tax_declaration_previous.pdf",
                file_extension="pdf",
                file_size=fsize,
                submission_date=datetime.now(timezone.utc) - timedelta(days=400),
                expiry_date=today - timedelta(days=35),
                verification_status="EXPIRED",
                version=1,
                is_active=True
            )
            db.session.add(doc)

    # 4. EMP-1004: Ananya Verma - Pending in Verification Queue
    emp4 = Employee.query.filter_by(employee_id="EMP-1004").first()
    if emp4 and not emp4.documents.count():
        for dt_name in ["Aadhaar / Identity Proof", "Educational Certificate", "Bank Proof"]:
            dt = doc_types.get(dt_name)
            if dt:
                cname = f"submission_{clean_doc_filename(dt_name)}"
                rel_path, fsize = create_sample_physical_file(emp4.employee_id, cname)
                doc = EmployeeDocument(
                    employee_id=emp4.employee_id,
                    document_type_id=dt.id,
                    file_path=rel_path,
                    file_name=cname,
                    file_extension="pdf",
                    file_size=fsize,
                    submission_date=datetime.now(timezone.utc) - timedelta(days=2),
                    verification_status="SUBMITTED",
                    version=1,
                    is_active=True
                )
                db.session.add(doc)

    # 6. EMP-1006: Sneha Reddy - Fully Compliant (100%)
    emp6 = Employee.query.filter_by(employee_id="EMP-1006").first()
    if emp6 and not emp6.documents.count():
        for dt_name in ["Aadhaar / Identity Proof", "PAN", "Educational Certificate", "Employment Agreement", "Bank Proof", "Address Proof", "Background Verification", "Tax Declaration"]:
            dt = doc_types.get(dt_name)
            if dt:
                cname = f"ops_{clean_doc_filename(dt_name)}"
                rel_path, fsize = create_sample_physical_file(emp6.employee_id, cname)
                exp_date = today + timedelta(days=300) if dt.validity_period > 0 else None
                doc = EmployeeDocument(
                    employee_id=emp6.employee_id,
                    document_type_id=dt.id,
                    file_path=rel_path,
                    file_name=cname,
                    file_extension="pdf",
                    file_size=fsize,
                    submission_date=datetime.now(timezone.utc) - timedelta(days=120),
                    expiry_date=exp_date,
                    verification_status="VERIFIED",
                    version=1,
                    is_active=True
                )
                db.session.add(doc)

    db.session.commit()

    # Recalculate compliance for all employees
    ComplianceService.recalculate_all_employees()

    # Generate initial reminders & notifications
    NotificationService.generate_all_reminders()

    print("Demo workforce, document vault, compliance scoring, and notifications seeded successfully.")
