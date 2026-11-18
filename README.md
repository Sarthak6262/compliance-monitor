# Enterprise Employee Document & Compliance Automation System
## Stage 1: Backend Development – Technical Specification & Developer Guide

### 1. Project Overview

The **Enterprise Employee Document & Compliance Automation System** is a production-oriented Python Flask backend designed for human resources and corporate compliance departments. It provides centralized employee profile management, configurable mandatory document requirements, automated document verification workflows, expiration tracking, real-time compliance scoring, deduplicated notification dispatch, executive dashboard analytics, and compliance reporting.

---

### 2. Technology Stack

- **Language & Runtime:** Python 3.10+ (tested on Python 3.14.3)
- **Web Framework:** Flask 3.x (Application Factory Pattern with Blueprints)
- **Database & ORM:** SQLAlchemy 2.x & Flask-SQLAlchemy 3.x (Compatible with SQLite and MySQL)
- **Database Migrations:** Flask-Migrate 4.x & Alembic
- **Data Analytics & Reporting:** Pandas 3.x
- **Authentication:** PyJWT (Stateless Bearer Tokens) & Werkzeug Security (Scrypt/PBKDF2 Password Hashing)
- **CORS Support:** Flask-CORS
- **Configuration & Environment:** python-dotenv
- **Testing Framework:** pytest 9.x (41 automated tests, 100% pass rate)

---

### 3. Project Structure

```text
enterprise-document-compliance/
│
├── app/
│   ├── __init__.py                 # Application factory & centralized error handlers
│   ├── config.py                   # Environment-specific configuration classes
│   ├── extensions.py               # Database, Migration, and CORS extensions
│   │
│   ├── routes/
│   │   ├── auth_routes.py          # /api/auth (Login, Register, Profile)
│   │   ├── employee_routes.py      # /api/employees (CRUD, Search, Documents)
│   │   ├── document_routes.py      # /api/document-types & /api/documents
│   │   ├── verification_routes.py  # /api/documents/.../verify, reject, review
│   │   ├── compliance_routes.py    # /api/compliance (Summary, Expired, Missing)
│   │   ├── dashboard_routes.py     # /api/dashboard (Overview, Departments, CSV)
│   │   └── notification_routes.py  # /api/notifications (Reminders, Mark Read)
│   │
│   ├── services/
│   │   ├── auth_service.py         # JWT tokens & RBAC decorators
│   │   ├── employee_service.py     # Employee lifecycle & directory initialization
│   │   ├── document_service.py     # Document master & secure upload processing
│   │   ├── verification_service.py # Verification workflow state machine
│   │   ├── compliance_service.py   # Compliance validation engine & scoring
│   │   ├── notification_service.py # Automated reminder generation & deduplication
│   │   └── report_service.py       # SQL aggregation & Pandas CSV generation
│   │
│   ├── models/
│   │   ├── user.py                 # Users & password hashing
│   │   ├── employee.py             # Employee entity
│   │   ├── document_type.py        # Master document requirements
│   │   ├── employee_document.py    # Document metadata & versioning
│   │   ├── verification.py         # Verification audit trail
│   │   ├── compliance.py           # Employee compliance scores & reasons
│   │   ├── notification.py         # Notifications & reminders
│   │   └── audit_log.py            # Comprehensive system audit log
│   │
│   ├── repositories/
│   │   └── database_repository.py  # Query encapsulation & transaction handlers
│   │
│   └── utils/
│       ├── response_handler.py     # Standardized JSON response envelope
│       ├── validators.py           # RFC regex, date & payload validators
│       ├── file_handler.py         # Magic-byte check, UUID filenames, path traversal prevention
│       ├── logger.py               # Multi-file rotating loggers
│       └── db_seeder.py            # Default document types & initial admin seeding
│
├── automation/
│   ├── expiry_checker.py           # Automated document expiration scanner
│   ├── compliance_checker.py       # Organization-wide compliance evaluation
│   ├── reminder_generator.py       # Reminder generation engine
│   └── report_generator.py         # Executive compliance report & CSV generator
│
├── documents/                      # Secure file storage (isolated per employee)
│   └── reports/                    # Generated automated report outputs
├── logs/                           # application.log, errors.log, compliance.log
├── migrations/                     # Alembic database migrations
├── instance/                       # SQLite development database location
├── tests/                          # 41 comprehensive pytest test cases
├── .env.example                    # Environment variable template
├── .gitignore                      # Git exclusion rules
├── requirements.txt                # Production and development dependencies
├── run.py                          # Server launcher and CLI commands
├── ARCHITECTURE.md                 # Detailed architecture & Mermaid diagrams
├── postman_collection.json         # Complete Postman API Collection
└── README.md                       # Master Documentation
```

---

### 4. Getting Started & Installation

#### 4.1 Prerequisites
- Python 3.10+ (or Python 3.14)
- Git

#### 4.2 Clone and Setup Environment
```bash
# Clone the repository
git clone <repository_url>
cd "week 2 project"

# Create a virtual environment
python -m venv .venv

# Activate virtual environment
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 4.3 Configure Environment Variables
Copy the environment template:
```bash
cp .env.example .env
```
Edit `.env` if custom database URLs or secret keys are required. By default, it uses SQLite located in `instance/compliance_system.db`.

#### 4.4 Initialize and Seed Database
Run the initialization CLI command to create all tables and populate the 9 default document types and default administrative accounts:
```bash
python run.py init-db
```

Default credentials seeded:
- **Admin Account:** `admin` / `AdminPassword123!` (Role: `ADMIN`)
- **HR Account:** `hr_officer` / `HROfficer123!` (Role: `HR`)

#### 4.5 Start the Server
```bash
python run.py
```
The server starts on `http://127.0.0.1:5000`.

---

### 5. API Response Standard

All endpoints return a predictable JSON envelope:

#### Successful Response (`200 OK`, `201 Created`):
```json
{
  "success": true,
  "message": "Employee created successfully.",
  "data": {
    "employee_id": "EMP10045",
    "employee_name": "Rahul Sharma"
  }
}
```

#### Paginated Response (`200 OK`):
```json
{
  "success": true,
  "message": "Employees retrieved successfully.",
  "data": [...],
  "pagination": {
    "total": 125,
    "page": 1,
    "per_page": 20,
    "total_pages": 7,
    "has_next": true,
    "has_prev": false
  }
}
```

#### Error Response (`400`, `401`, `403`, `404`, `409`, `422`, `500`):
```json
{
  "success": false,
  "message": "Field 'rejection_reason' is required to reject a document.",
  "error_code": "REJECTION_REASON_REQUIRED",
  "details": null
}
```

---

### 6. API Reference Summary

| Module | Method | Endpoint | Description | Auth Required |
|---|---|---|---|---|
| **Auth** | `POST` | `/api/auth/login` | Login and receive JWT access token | No |
| **Auth** | `POST` | `/api/auth/register` | Register new user account | No |
| **Auth** | `GET` | `/api/auth/me` | Get authenticated user profile | Bearer Token |
| **Health** | `GET` | `/api/health` | Service health status | No |
| **Employees** | `POST` | `/api/employees` | Register new employee & init folder | ADMIN, HR |
| **Employees** | `GET` | `/api/employees` | List employees (search, filters, pagination) | Bearer Token |
| **Employees** | `GET` | `/api/employees/<id>` | Full employee details with compliance | Bearer Token |
| **Employees** | `PUT` | `/api/employees/<id>` | Update employee information | ADMIN, HR |
| **Employees** | `DELETE` | `/api/employees/<id>` | Deactivate employee | ADMIN |
| **Employees** | `POST` | `/api/employees/<id>/documents` | Submit document (multipart file upload) | Bearer Token |
| **Employees** | `GET` | `/api/employees/<id>/documents` | List employee's submitted documents | Bearer Token |
| **Document Types** | `POST` | `/api/document-types` | Create document type | ADMIN, HR |
| **Document Types** | `GET` | `/api/document-types` | List document types | Bearer Token |
| **Document Types** | `GET` | `/api/document-types/<id>` | Get document type by ID | Bearer Token |
| **Document Types** | `PUT` | `/api/document-types/<id>` | Update document type | ADMIN, HR |
| **Documents** | `GET` | `/api/documents/<id>` | Document metadata & verification history | Bearer Token |
| **Documents** | `PUT` | `/api/documents/<id>` | Update document metadata | ADMIN, HR |
| **Documents** | `GET` | `/api/documents/<id>/download` | Securely download physical file | Bearer Token |
| **Verification** | `GET` | `/api/documents/pending` | List pending documents | ADMIN, HR |
| **Verification** | `PUT` | `/api/documents/<id>/review` | Transition to `UNDER_REVIEW` | ADMIN, HR |
| **Verification** | `PUT` | `/api/documents/<id>/verify` | Approve document (`VERIFIED`) | ADMIN, HR |
| **Verification** | `PUT` | `/api/documents/<id>/reject` | Reject document with mandatory reason | ADMIN, HR |
| **Compliance** | `GET` | `/api/compliance/summary` | Organization compliance metrics | Bearer Token |
| **Compliance** | `GET` | `/api/compliance/employee/<id>` | Individual employee compliance details | Bearer Token |
| **Compliance** | `GET` | `/api/compliance/expired` | Employees with expired documents | ADMIN, HR |
| **Compliance** | `GET` | `/api/compliance/expiring` | Documents expiring within 30 days | ADMIN, HR |
| **Compliance** | `GET` | `/api/compliance/missing` | Employees with missing mandatory docs | ADMIN, HR |
| **Compliance** | `POST` | `/api/compliance/recalculate` | Trigger system-wide recalculation | ADMIN, HR |
| **Dashboard** | `GET` | `/api/dashboard/overview` | Executive KPI dashboard summary | ADMIN, HR |
| **Dashboard** | `GET` | `/api/dashboard/departments` | Department-level compliance aggregates | ADMIN, HR |
| **Dashboard** | `GET` | `/api/dashboard/report` | Executive compliance report (Text + JSON) | ADMIN, HR |
| **Dashboard** | `GET` | `/api/dashboard/export-csv` | Download compliance dataset as CSV | ADMIN, HR |
| **Notifications** | `GET` | `/api/notifications` | List notifications (paginated) | Bearer Token |
| **Notifications** | `GET` | `/api/notifications/<id>` | Get single notification | Bearer Token |
| **Notifications** | `PUT` | `/api/notifications/<id>/read` | Mark notification as read | Bearer Token |
| **Notifications** | `POST` | `/api/notifications/generate-reminders` | Trigger reminder sweep | ADMIN, HR |

---

### 7. Background Automation Scripts

The system includes standalone automation scripts that can be invoked via system schedulers (Windows Task Scheduler, Linux cron) or CI/CD pipelines:

```bash
# 1. Check document expirations and update status to EXPIRED
python automation/expiry_checker.py

# 2. Re-evaluate compliance score for all active employees
python automation/compliance_checker.py

# 3. Generate deduplicated reminders for missing, expired, and expiring documents
python automation/reminder_generator.py

# 4. Generate and save executive compliance text report and CSV dataset
python automation/report_generator.py
```

---

### 8. Testing Suite

The application includes 41 comprehensive automated tests covering all modules:
- Foundation and healthcheck
- Database models, relations, cascades, and constraints
- Authentication and token lifecycle
- Employee CRUD and search
- Document type management
- File upload security and binary magic-byte inspection
- HR document verification state machine
- Compliance scoring engine and threshold classifications
- Automated reminder generation and deduplication
- Executive dashboard and CSV reporting

To execute the test suite:
```bash
pytest -v
```

Output:
```text
============================= 41 passed in 9.30s ==============================
```

---

### 9. Postman Collection

A complete Postman collection is available at `postman_collection.json`.
1. Import `postman_collection.json` into Postman.
2. Run the `Login (Admin / HR)` request under `1. Authentication`.
3. The test script automatically captures the returned JWT token and sets it as the `{{token}}` variable for all subsequent authenticated requests.

---

### 10. Stage 2 Frontend Integration Readiness

The backend has been verified against all Stage 1 completion criteria:
- All APIs return clean JSON responses with consistent structures.
- CORS is enabled across `/api/*`.
- Standard HTTP status codes are strictly followed.
- File downloads are served securely via binary stream without exposing internal host paths.
- Pagination metadata includes total, pages, current page, and directional flags.
