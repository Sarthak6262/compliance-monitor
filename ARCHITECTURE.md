# Enterprise Employee Document & Compliance Automation System
## Architecture & Technical Design Specification – Stage 1

### 1. Architectural Overview

The system is engineered as an enterprise-grade, modular Python Flask backend designed to centralize HR employee records, automate document verification workflows, track validity and expiration periods, enforce compliance policies, and generate executive analytics.

```mermaid
flowchart TD
    Client["Client / Postman / Future Frontend (React / Vue)"]
    
    subgraph RoutingLayer ["1. Routing Layer (Flask Blueprints)"]
        AuthBP["Auth Routes (/api/auth)"]
        EmpBP["Employee Routes (/api/employees)"]
        DocBP["Document Routes (/api/documents & /api/document-types)"]
        VerBP["Verification Routes (/api/documents/.../verify)"]
        CompBP["Compliance Routes (/api/compliance)"]
        DashBP["Dashboard Routes (/api/dashboard)"]
        NotifBP["Notification Routes (/api/notifications)"]
    end

    subgraph ServiceLayer ["2. Business Logic & Domain Services"]
        AuthService["AuthService (JWT / RBAC)"]
        EmployeeService["EmployeeService"]
        DocumentService["DocumentService"]
        VerificationService["VerificationService"]
        ComplianceService["ComplianceService (Engine & Scoring)"]
        NotificationService["NotificationService (Deduplication)"]
        ReportService["ReportService (Aggregations & Pandas CSV)"]
    end

    subgraph DataAccessLayer ["3. Data Access & Repositories"]
        BaseRepo["BaseRepository (Transactions & Commits)"]
        EmpRepo["EmployeeRepository"]
        DocTypeRepo["DocumentTypeRepository"]
        DocRepo["DocumentRepository"]
        CompRepo["ComplianceRepository"]
        NotifRepo["NotificationRepository"]
        AuditRepo["AuditLogRepository"]
        UserRepo["UserRepository"]
    end

    subgraph StorageLayer ["4. Persistence Layer"]
        DB[("Relational Database (SQLite / MySQL)")]
        DiskStorage["Secure Employee Document Vault (documents/<emp_id>/)"]
        LogFiles["Separated Logging (application.log, errors.log, compliance.log)"]
    end

    subgraph AutomationLayer ["5. Background Automation Layer"]
        ExpCheck["automation/expiry_checker.py"]
        CompCheck["automation/compliance_checker.py"]
        RemindGen["automation/reminder_generator.py"]
        RepGen["automation/report_generator.py"]
    end

    Client --> RoutingLayer
    RoutingLayer --> ServiceLayer
    AutomationLayer --> ServiceLayer
    ServiceLayer --> DataAccessLayer
    DataAccessLayer --> DB
    ServiceLayer --> DiskStorage
    ServiceLayer --> LogFiles
```

---

### 2. Layered Responsibilities & Separation of Concerns

1. **Routing Layer (`app/routes/`)**:
   - Accepts HTTP requests and performs preliminary request validation.
   - Enforces authentication (`@token_required`) and role-based authorization (`@roles_required`).
   - Delegates business logic to the respective service class.
   - Returns responses using standardized JSON response handlers (`success_response`, `error_response`, `paginated_response`).
   - Never directly queries the database or performs calculations.

2. **Service Layer (`app/services/`)**:
   - Encapsulates all domain business rules, state transitions, and compliance scoring.
   - Manages atomic transactions across multiple database tables.
   - Triggers audit logging and compliance recalculations.
   - Provides safe file handling and metadata sanitization.

3. **Model Layer (`app/models/`)**:
   - Defines SQLAlchemy entities, column data types, foreign keys, constraints, and indexes.
   - Provides serialization methods (`to_dict()`) ensuring internal server file paths and credentials are never exposed.

4. **Repository Layer (`app/repositories/`)**:
   - Encapsulates database queries, filtering, aggregation, and pagination logic.
   - Isolates SQLAlchemy 2.0 query syntax from domain business services.

5. **Utils Layer (`app/utils/`)**:
   - `file_handler.py`: Safe MIME/magic byte inspection, filename sanitization, UUID generation, directory confinement.
   - `validators.py`: Reusable regex and type validators for email, dates, employee IDs, and query parameters.
   - `response_handler.py`: Standard API envelope generation.
   - `logger.py`: Rotating file handlers for general application, error, and compliance auditing.

6. **Automation Layer (`automation/`)**:
   - Independent background scripts that can be invoked via cron jobs, scheduled tasks, or on demand.
   - Safe to run repeatedly without generating duplicate notifications or inconsistent records.

---

### 3. Database Schema & Entity Relationships

```mermaid
erDiagram
    employees ||--o{ employee_documents : "owns"
    employees ||--o| compliance_records : "has"
    employees ||--o{ notifications : "receives"
    document_types ||--o{ employee_documents : "categorizes"
    employee_documents ||--o{ document_verifications : "has history"
    users ||--o{ audit_logs : "triggers"

    employees {
        int id PK
        string employee_id UK "EMP10045"
        string employee_name
        string email UK
        string department
        string designation
        date joining_date
        string employment_status "ACTIVE, INACTIVE"
        string location
        string manager
        datetime created_date
        datetime updated_date
    }

    document_types {
        int id PK
        string document_name UK
        boolean mandatory
        int validity_period "in days"
        string applicable_to "ALL, FULL_TIME"
        string status "ACTIVE, INACTIVE"
        datetime created_date
        datetime updated_date
    }

    employee_documents {
        int id PK
        string employee_id FK
        int document_type_id FK
        string file_name "Original Safe Name"
        string file_path "EMP10045/uuid.pdf"
        string file_extension "PDF, JPG, PNG"
        int file_size "in bytes"
        datetime submission_date
        date expiry_date
        string verification_status "SUBMITTED, UNDER_REVIEW, VERIFIED, REJECTED, EXPIRED"
        int version
        boolean is_active
        datetime created_date
        datetime updated_date
    }

    document_verifications {
        int id PK
        int document_id FK
        string action "REVIEW_STARTED, VERIFIED, REJECTED"
        text rejection_reason
        string reviewer_id
        string reviewer_role
        text comments
        datetime verified_at
    }

    compliance_records {
        int id PK
        string employee_id FK, UK
        float compliance_score "0.0 - 100.0"
        string risk_classification "Fully Compliant, Partially Compliant, High Risk"
        int total_mandatory_docs
        int verified_mandatory_docs
        int missing_docs_count
        int expired_docs_count
        int expiring_docs_count
        int rejected_docs_count
        text non_compliance_reasons "JSON Array"
        datetime last_calculated_at
    }

    notifications {
        int id PK
        string employee_id FK
        int document_id FK
        int document_type_id FK
        string notification_type "MISSING, EXPIRED, EXPIRING, REJECTED"
        string title
        text message
        text action_required
        string status "UNREAD, READ, DISMISSED"
        date due_date
        datetime created_at
        datetime read_at
    }

    audit_logs {
        int id PK
        string user_id
        string action
        string entity
        string entity_id
        text description
        string ip_address
        datetime timestamp
    }

    users {
        int id PK
        string username UK
        string email UK
        string password_hash
        string role "ADMIN, HR, EMPLOYEE"
        boolean is_active
        datetime created_at
        datetime updated_at
    }
```

---

### 4. Verification Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED: Employee Uploads File
    SUBMITTED --> UNDER_REVIEW: HR Initiates Review
    UNDER_REVIEW --> VERIFIED: HR Approves Document
    UNDER_REVIEW --> REJECTED: HR Rejects (Reason Required)
    SUBMITTED --> REJECTED: Direct Rejection
    VERIFIED --> EXPIRED: Current Date > Expiry Date
    REJECTED --> SUBMITTED: Resubmission (Version Incremented)
    EXPIRED --> SUBMITTED: Renewal (Version Incremented)
```

---

### 5. Compliance Scoring Engine & Risk Classification

- **Formula:**
  $$\text{Compliance Score} = \left(\frac{\text{Verified Mandatory Documents}}{\text{Total Applicable Mandatory Documents}}\right) \times 100$$
- **Edge Case (Zero Applicable Documents):**
  $\text{Score} = 100.0\%$, classified as *Fully Compliant*.
- **Classification Thresholds:**
  - **90.0% – 100.0%**: *Fully Compliant*
  - **70.0% – 89.9%**: *Partially Compliant*
  - **Below 70.0%**: *High Risk*
- **Audit Rules:**
  - Non-verified documents (`SUBMITTED`, `UNDER_REVIEW`, `REJECTED`, `EXPIRED`, `NOT_SUBMITTED`) contribute 0 to verified count.
  - Only active, latest versions of documents are considered.

---

### 6. Security & Hardening Architecture

1. **Authentication & Authorization:**
   - Stateless JWT tokens (HMAC-SHA256) signed with server secret keys.
   - Passwords hashed using scrypt/pbkdf2 via `werkzeug.security`.
   - Role-Based Access Control (`ADMIN`, `HR`, `EMPLOYEE`).
2. **File Upload Security:**
   - Client filenames sanitized with `werkzeug.utils.secure_filename`.
   - Magic byte validation checks stream header bytes against real binary signatures (PDF: `%PDF-`, PNG: `\x89PNG\r\n\x1a\n`, JPEG: `\xff\xd8\xff`).
   - Server assigns unique UUID filenames (`uuid.uuid4().hex + ext`).
   - Strictly confined to `documents/<employee_id>/` with path traversal guards.
   - Internal physical server paths are stripped from API outputs.
3. **Information Disclosure Prevention:**
   - Stack traces and internal database errors are swallowed by centralized exception handlers.
   - Consistent JSON envelope returned for both success and error states.
