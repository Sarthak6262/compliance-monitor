# Compliance Monitor — Enterprise Employee Document & Compliance Automation System

> **Live Deployment (Embarko):** [https://hr-compliance-monitor.embarko.app](https://hr-compliance-monitor.embarko.app)  
> **GitHub Repository:** [https://github.com/Sarthak6262/compliance-monitor](https://github.com/Sarthak6262/compliance-monitor)

A full-stack enterprise HR compliance management platform built with **Python (Flask)**, **SQLAlchemy**, **Pandas**, and **React (TypeScript + Tailwind CSS)**. Designed to centralize employee records, enforce mandatory document policies, automate expiry monitoring, score compliance risk in real time, and generate actionable HR reports.

---

## 1. Project Introduction

In medium and large organizations, HR teams manage thousands of employee compliance documents—identity proofs, tax declarations, educational certificates, employment agreements, and background verifications. Manual spreadsheet tracking creates blind spots around missing submissions, unverified uploads, and lapsed documents.

**Compliance Monitor** solves this by combining a modular Flask REST API backend, standalone Python automation workers, and a modern React + TypeScript HR dashboard into a unified system with role-based access control, automated scoring, and an end-to-end audit trail.

---

## 2. Project Objectives

- Centralize employee onboarding profiles and isolate uploaded documents into employee-specific storage folders.
- Store configurable mandatory/optional document requirements and validity periods in the database.
- Enforce multi-layer file upload security (extension whitelist, file size cap, magic-byte validation, and path traversal defense).
- Streamline HR document review through an auditable verification workflow (`SUBMITTED` → `UNDER_REVIEW` → `VERIFIED` / `REJECTED`).
- Continuously detect missing mandatory documents, expired documents, documents expiring within 30 days, and overdue reviews.
- Quantify workforce compliance with configurable score thresholds and risk tiers (`Fully Compliant`, `Partially Compliant`, `High Risk`).
- Deliver real-time executive KPIs, department analytics, deduplicated reminders, and CSV exports.

---

## 3. Main Features

- **Employee Management Module:** Create, update, search, filter (by department/status), paginate, and deactivate employees with automatic disk directory creation (`documents/<employee_id>/`).
- **Document Types Registry:** Define document policies (`Mandatory`, `Validity Period`, `Applicable To`, `ACTIVE`/`INACTIVE`) stored dynamically in SQL.
- **Secure Document Upload & Vault:** Upload `PDF`, `JPG`, `JPEG`, and `PNG` files up to 16 MB with binary magic-byte inspection (`%PDF-`, `\xFF\xD8\xFF`, `\x89PNG`), version tracking, and cross-employee download isolation (`403 Forbidden` for unauthorized employee access).
- **HR Verification Workflow:** Move submissions to `UNDER_REVIEW`, approve (`VERIFIED`), or reject (`REJECTED`) with mandatory rejection reasons and full verification history.
- **Compliance Validation & Scoring Engine:**
  - Formula: `Compliance Score = (Verified Mandatory Documents / Total Applicable Mandatory Documents) × 100`
  - Tiers: **Fully Compliant** (`≥ 90%`), **Partially Compliant** (`70% – 89%`), **High Risk** (`< 70%`).
- **Expiry Monitoring & Automated Reminders:** Standalone Python automation scripts + unified scheduler (`run-scheduler`) to flag `EXPIRED` documents, generate deduplicated alerts, and optionally dispatch SMTP email notifications.
- **Executive Dashboard & Pandas CSV Reports:** SQL-aggregated organization KPIs, department-wise breakdowns, interactive Recharts visualizations, and downloadable Pandas CSV datasets with dynamic `Action Required` guidance.
- **Security, Audit Trail & Logging:** Stateless JWT authentication, role-based decorators (`ADMIN`, `HR`, `EMPLOYEE`), custom domain exceptions, immutable `audit_logs`, and 3-tier rotating log files (`application.log`, `errors.log`, `compliance.log`).

---

## 4. Technology Stack

### Backend & Automation
- **Language:** Python 3.10+ (tested on Python 3.14)
- **Web Framework:** Flask 3.x (Application Factory + Modular Blueprints)
- **ORM & Database:** SQLAlchemy 2.x, Flask-SQLAlchemy, Flask-Migrate (SQLite for local dev, MySQL-compatible)
- **Data Processing:** Pandas (CSV report exports)
- **Authentication & Security:** PyJWT (Bearer tokens), Werkzeug password hashing
- **Testing:** pytest (51 automated unit, integration, and end-to-end scenario tests)

### Frontend
- **Framework:** React + TypeScript + Vite
- **Styling:** Tailwind CSS (`Plus Jakarta Sans`, clean enterprise UI)
- **Routing & HTTP:** React Router DOM, Axios (with JWT request/response interceptors)
- **Forms & Validation:** React Hook Form, Zod
- **Charts & UI:** Recharts, Lucide React, Sonner (toast notifications)

---

## 5. Project Architecture

```mermaid
flowchart TD
    UI["React + TypeScript SPA (Vite :9030)"] -->|"/api/* (JWT Bearer)"| Routes

    subgraph Backend ["Flask REST API (:9031)"]
        Routes["Routes Layer (Blueprints)"] --> Services["Services Layer (Business Logic)"]
        Services --> Repos["Repository Layer (Database Access)"]
        Repos --> Models["SQLAlchemy Models (7 Tables)"]
        Services --> Utils["Utils (Validators, Magic-Byte File Handler, Exceptions, Loggers)"]
    end

    Models --> DB[("SQLite / MySQL Database")]
    Utils --> Vault["Employee Document Vault (documents/)"]
    Utils --> Logs["Rotating Logs (application.log, errors.log, compliance.log)"]

    subgraph Automation ["Standalone Automation Workers"]
        Sched["scheduler.py / run-scheduler"] --> Exp["expiry_checker.py"]
        Sched --> Comp["compliance_checker.py"]
        Sched --> Rem["reminder_generator.py"]
        Sched --> Rep["report_generator.py"]
    end

    Automation --> Services
```

---

## 6. Folder Structure

```text
compliance-monitor/
│
├── app/
│   ├── __init__.py                 # Application factory, blueprints & centralized error handlers
│   ├── config.py                   # Development, Testing & Production configuration classes
│   ├── extensions.py               # SQLAlchemy, Migrate & CORS extension instances
│   │
│   ├── routes/
│   │   ├── auth_routes.py          # /api/auth (login, register, me)
│   │   ├── employee_routes.py      # /api/employees (CRUD, search, employee documents)
│   │   ├── document_routes.py      # /api/document-types & /api/documents (vault, download)
│   │   ├── verification_routes.py  # /api/documents/pending, review, verify, reject
│   │   ├── compliance_routes.py    # /api/compliance (summary, expired, expiring, missing)
│   │   ├── dashboard_routes.py     # /api/dashboard (overview, departments, report, export-csv)
│   │   └── notification_routes.py  # /api/notifications (list, mark read, generate reminders)
│   │
│   ├── services/
│   │   ├── auth_service.py         # JWT lifecycle & RBAC decorators
│   │   ├── employee_service.py     # Employee business rules & folder creation
│   │   ├── document_service.py     # Document policies & secure upload processing
│   │   ├── verification_service.py # Transactional verification state machine
│   │   ├── compliance_service.py   # Compliance scoring & risk evaluation engine
│   │   ├── notification_service.py # Deduplicated reminder generation
│   │   ├── email_service.py        # Optional SMTP TLS email notification service
│   │   └── report_service.py       # SQL aggregations & Pandas CSV report builder
│   │
│   ├── models/                     # User, Employee, DocumentType, EmployeeDocument,
│   │                               # DocumentVerification, ComplianceRecord, Notification, AuditLog
│   ├── repositories/
│   │   └── database_repository.py  # Reusable queries & audit helpers
│   │
│   └── utils/
│       ├── validators.py           # Email, ID, date, status & pagination validators
│       ├── file_handler.py         # Magic-byte validation, UUID naming & traversal checks
│       ├── exceptions.py           # Custom domain exception classes
│       ├── response_handler.py     # Uniform JSON success/error/paginated envelopes
│       ├── logger.py               # Rotating handlers for application/errors/compliance logs
│       └── db_seeder.py            # Default rules, accounts & demo workforce seeder
│
├── automation/
│   ├── expiry_checker.py           # Marks expired documents & recalculates compliance
│   ├── compliance_checker.py       # Organization-wide compliance sweep
│   ├── reminder_generator.py       # Generates missing/expiring/overdue reminders
│   ├── report_generator.py         # Saves text summary & CSV snapshot reports
│   └── scheduler.py                # Unified daily compliance cycle runner
│
├── frontend/                       # React + TypeScript + Tailwind CSS application
│   ├── src/
│   │   ├── components/             # Common UI primitives, layout, Navbar, Sidebar
│   │   ├── context/                # AuthContext (JWT session & role helpers)
│   │   ├── pages/                  # Auth, Dashboard, Employees, Documents, Verification,
│   │   │                           # Compliance, Expiry, Notifications, Reports, Settings
│   │   ├── services/               # Axios client & modular API service modules
│   │   ├── types/                  # TypeScript interfaces matching backend responses
│   │   └── utils/                  # Helper utilities
│   ├── .env.example
│   ├── package.json
│   └── vite.config.ts              # Vite dev server (:9030) & /api proxy (:9031)
│
├── tests/                          # Pytest suite (51 automated tests across 11 files)
├── documents/                      # Local uploaded document vault (gitignored)
├── logs/                           # Local log files (gitignored)
├── migrations/                     # Alembic database migrations
├── .env.example                    # Backend environment template
├── .gitignore                      # Excludes secrets, DBs, uploads, logs, venv & node_modules
├── postman_collection.json         # Importable Postman REST API collection
├── requirements.txt                # Python dependencies
└── run.py                          # Flask runner & CLI commands
```

---

## 7. Installation Instructions

### Prerequisites
- **Python** 3.10+
- **Node.js** 18+ and **npm**
- **Git**

### Clone the Repository
```bash
git clone https://github.com/sarthak6262/compliance-monitor.git
cd compliance-monitor
```

### Backend Installation
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### Frontend Installation
```bash
cd frontend
npm install
cd ..
```

---

## 8. Environment Configuration

Copy the backend environment template and configure your local values:

```bash
cp .env.example .env
```

Key variables in `.env.example` (never commit `.env` to Git):

```env
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=change-this-in-production-use-a-strong-secret-key-32-chars-min
JWT_SECRET_KEY=change-this-jwt-secret-in-production-environment-secure

HOST=0.0.0.0
PORT=9031
DEBUG=True

DATABASE_URL=sqlite:///instance/compliance_system.db
UPLOAD_FOLDER=documents
MAX_CONTENT_LENGTH=16777216

EXPIRY_WARNING_DAYS=30
VERIFICATION_PENDING_THRESHOLD_DAYS=7
COMPLIANCE_HIGH_RISK_THRESHOLD=70.0
COMPLIANCE_FULLY_COMPLIANT_THRESHOLD=90.0
LOG_LEVEL=INFO
```

For the frontend, copy `frontend/.env.example` to `frontend/.env` if needed (`VITE_API_BASE_URL=/api`). During local development, Vite proxies `/api/*` directly to `http://127.0.0.1:9031`.

---

## 9. Database Setup

Initialize the database schema, default document types, and default HR/Admin accounts:

```bash
python run.py init-db
```

*(Optional)* Populate a realistic sample workforce (6 employees with demo compliance tiers and PDFs):

```bash
python run.py seed-demo
```

**Default Seeded Login Accounts (Local Development):**
- **Admin:** `admin` / `AdminPassword123!` (`ADMIN`)
- **HR Officer:** `hr_officer` / `HROfficer123!` (`HR`)

---

## 10. How to Run the Backend

Make sure the Python virtual environment is activated, then start the Flask server:

```bash
python run.py
```

The backend API will run on **`http://127.0.0.1:9031`** (`GET /api/health` returns service health).

### Running Background Automation & Tests
```bash
# Execute all 4 automation steps (expiry check, compliance sweep, reminders, report snapshot)
python run.py run-scheduler

# Run the complete pytest suite (51 tests)
pytest -v
```

---

## 11. How to Run the Frontend

Open a second terminal inside the `frontend/` directory:

```bash
cd frontend
npm run dev
```

The frontend application will run on **`http://localhost:9030`**.

To build production static assets:
```bash
npm run build
```

---

## 12. API Documentation

All endpoints return a consistent JSON envelope (`{ "success": true|false, "message": "...", "data": ... }`). A complete Postman collection is included at [`postman_collection.json`](postman_collection.json).

| Module | Method | Endpoint | Description | Access |
| :--- | :--- | :--- | :--- | :--- |
| **Auth** | `POST` | `/api/auth/login` | Authenticate user and return JWT | Public |
| **Auth** | `POST` | `/api/auth/register` | Register a new user account | Public |
| **Auth** | `GET` | `/api/auth/me` | Retrieve current user details | Authenticated |
| **Health** | `GET` | `/api/health` | Check API health status | Public |
| **Employees** | `POST` | `/api/employees` | Create employee & document directory | ADMIN, HR |
| **Employees** | `GET` | `/api/employees` | Search, filter & paginate employees | Authenticated |
| **Employees** | `GET` | `/api/employees/<id>` | Get employee details & compliance | Authenticated |
| **Employees** | `PUT` | `/api/employees/<id>` | Update employee record | ADMIN, HR |
| **Employees** | `DELETE` | `/api/employees/<id>` | Deactivate employee | ADMIN |
| **Employees** | `POST` | `/api/employees/<id>/documents` | Upload employee document (`multipart/form-data`) | Authenticated |
| **Employees** | `GET` | `/api/employees/<id>/documents` | List documents for an employee | Authenticated |
| **Document Types** | `POST` / `GET` | `/api/document-types` | Create or list document rules | ADMIN, HR / Auth |
| **Document Types** | `GET` / `PUT` | `/api/document-types/<id>` | Get or update document rule | Auth / ADMIN, HR |
| **Documents** | `GET` | `/api/documents` | Query global document vault (role-scoped) | Authenticated |
| **Documents** | `GET` / `PUT` | `/api/documents/<id>` | View details/history or update metadata | Auth / ADMIN, HR |
| **Documents** | `GET` | `/api/documents/<id>/download` | Download file (owner or HR/Admin only) | Authenticated |
| **Verification** | `GET` | `/api/documents/pending` | List documents pending verification | ADMIN, HR |
| **Verification** | `PUT` | `/api/documents/<id>/review` | Mark document `UNDER_REVIEW` | ADMIN, HR |
| **Verification** | `PUT` | `/api/documents/<id>/verify` | Approve document (`VERIFIED`) | ADMIN, HR |
| **Verification** | `PUT` | `/api/documents/<id>/reject` | Reject document with reason | ADMIN, HR |
| **Compliance** | `GET` | `/api/compliance/summary` | Organization compliance summary | Authenticated |
| **Compliance** | `GET` | `/api/compliance/employee/<id>` | Employee compliance score & breakdown | Authenticated |
| **Compliance** | `GET` | `/api/compliance/expired` | Employees with expired documents | ADMIN, HR |
| **Compliance** | `GET` | `/api/compliance/expiring` | Documents expiring within window | ADMIN, HR |
| **Compliance** | `GET` | `/api/compliance/missing` | Employees missing mandatory documents | ADMIN, HR |
| **Compliance** | `POST` | `/api/compliance/recalculate` | Recalculate compliance for all employees | ADMIN, HR |
| **Dashboard** | `GET` | `/api/dashboard/overview` | Overall HR dashboard KPIs | ADMIN, HR |
| **Dashboard** | `GET` | `/api/dashboard/departments` | Department-wise compliance metrics | ADMIN, HR |
| **Dashboard** | `GET` | `/api/dashboard/report` | Organization text & JSON report | ADMIN, HR |
| **Dashboard** | `GET` | `/api/dashboard/export-csv` | Export compliance dataset as CSV | ADMIN, HR |
| **Notifications** | `GET` | `/api/notifications` | Paginated compliance reminders | Authenticated |
| **Notifications** | `PUT` | `/api/notifications/<id>/read` | Mark notification as `READ` | Authenticated |
| **Notifications** | `POST` | `/api/notifications/generate-reminders` | Trigger reminder generation sweep | ADMIN, HR |

---

## 13. Screenshots

> Add UI screenshots in a `docs/screenshots/` folder and update the paths below when capturing your live views:

| View | Preview |
| :--- | :--- |
| **Login Portal** | `![Login Page](docs/screenshots/login.png)` |
| **Executive HR Dashboard** | `![HR Dashboard](docs/screenshots/dashboard.png)` |
| **Employee Compliance Dossier** | `![Employee Detail](docs/screenshots/employee-detail.png)` |
| **HR Verification Queue** | `![Verification Queue](docs/screenshots/verification-queue.png)` |

---

## 14. Future Enhancements

- Integration with cloud object storage (AWS S3 / Google Cloud Storage) for scalable multi-instance document storage.
- Automated OCR metadata extraction from uploaded identity and tax documents.
- Webhook integrations for Slack / Microsoft Teams HR compliance alerts.
- Scheduled cron execution via Celery / APScheduler in multi-worker production deployments.
- Bulk CSV employee onboarding import with validation error reporting.

---

## 15. Author

- **Author:** Sarthak Wakchaure
- **GitHub:** [https://github.com/sarthak6262](https://github.com/sarthak6262)
- **Project:** Compliance Monitor
