# Enterprise Employee Document & Compliance Automation System
## Stage 2 – Frontend Architecture & User Experience Documentation

---

### 1. Executive Summary & UI/UX Aesthetic
The frontend has been developed from the ground up as a modern, corporate, enterprise-grade SaaS web application adhering to the **Samsung One UI design language** (inspired directly by the Samsung India official web portal `samsung.com/in/`):

- **Typography:** Modern geometric sans-serif using Google Font **Plus Jakarta Sans** with clean letter spacing and high-contrast bold titles (`#000000`).
- **Color Palette:**
  - **Samsung Royal Blue:** `#0072DE` (hover `#005bb2`)
  - **Pitch Black:** `#000000` (used for primary high-contrast buttons, badges, and headers)
  - **Soft Neutral Surface:** `#F4F5F7` and `#FAFAFC`
  - **Card Background:** Pure White `#FFFFFF` with ultra-fine border `#F3F4F6` and subtle shadow elevation
  - **Compliance Indicators:** Emerald `#10B981` (Fully Compliant), Amber `#F59E0B` (Partially Compliant / Expiring Soon), Rose `#EF4444` (High Risk / Expired / Rejected)
- **Signature UI Patterns:**
  - **Iconic One UI Cards:** `rounded-3xl` (24px radius) floating cards.
  - **Pill Buttons & Badges:** `rounded-full` buttons with active scale micro-interactions.
  - **Floating Navbar & Collapsible Sidebar:** Clean side navigation with role-based feature gating and active route indicators.
  - **Toast Notifications:** Sonner modern toast notifications for immediate action feedback.

---

### 2. Frontend Technology Stack

| Layer | Technology | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Framework** | React + Vite | React 19 / Vite 8 | Fast HMR, modern bundling and rendering |
| **Language** | TypeScript | ~7.0.2 / ES2023 | Type safety across all models, DTOs, and API responses |
| **Styling** | Tailwind CSS + PostCSS | v4.3.5 | Utility-first CSS and custom Samsung One UI component classes |
| **Routing** | React Router DOM | v7.18.5 | Declarative client-side routing, protected routes, and redirects |
| **API Client** | Axios | v1.21.1 | Centralized HTTP client with JWT interceptor and 401 handling |
| **Icons** | Lucide React | v1.75.0 | Consistent modern iconography |
| **Charts** | Recharts | v3.11.0 | Interactive donut charts, departmental bar charts, tooltips |
| **Forms** | React Hook Form + Zod | v7.92.0 / v4.6.7 | Validated forms for employee onboarding, doc master, uploads |
| **Notifications** | Sonner | v2.0.8 | Elegant modern toast notifications |

---

### 3. Application Structure

```text
frontend/
├── src/
│   ├── assets/               # Branding assets & SVGs
│   ├── components/
│   │   ├── common/           # Reusable One UI Components
│   │   │   ├── Badge.tsx         # Samsung pill badge
│   │   │   ├── Button.tsx        # Pill button (primary, blue, secondary, danger)
│   │   │   ├── Card.tsx          # Rounded-3xl container card
│   │   │   ├── ConfirmDialog.tsx # Destructive confirmation modal
│   │   │   ├── DataTable.tsx     # Generic table with empty & loading states
│   │   │   ├── EmptyState.tsx    # Minimalist empty state illustration
│   │   │   ├── Input.tsx         # Floating/standard rounded input with error states
│   │   │   ├── LoadingSkeleton.tsx# Card & Table pulse skeleton loaders
│   │   │   ├── Modal.tsx         # Backdrop-blurred accessible modal dialog
│   │   │   ├── Pagination.tsx    # Responsive page navigation bar
│   │   │   └── Select.tsx        # Custom select dropdown
│   │   └── layout/
│   │       ├── AppLayout.tsx     # Main application layout with Sidebar & Navbar
│   │       ├── Navbar.tsx        # Top header with profile & notifications bell
│   │       ├── ProtectedRoute.tsx# Role-based route guard
│   │       └── Sidebar.tsx       # Collapsible navigation with badge counts
│   ├── context/
│   │   └── AuthContext.tsx       # Global authentication state, JWT storage, /auth/me
│   ├── pages/
│   │   ├── auth/
│   │   │   └── LoginPage.tsx     # Samsung card login with instant role autofill
│   │   ├── dashboard/
│   │   │   └── DashboardPage.tsx # Executive KPI cards, Recharts donut & bar charts
│   │   ├── employees/
│   │   │   ├── EmployeeListPage.tsx   # Workforce directory with search & filters
│   │   │   ├── EmployeeDetailPage.tsx # Comprehensive employee compliance dossier
│   │   │   └── components/
│   │   │       ├── EmployeeFormModal.tsx # Add/Edit employee modal
│   │   │       └── DocumentUploadModal.tsx # Drag-and-drop document upload
│   │   ├── documents/
│   │   │   ├── DocumentListPage.tsx   # Document vault & verification audit modal
│   │   │   ├── DocumentMasterPage.tsx # Master document type configuration
│   │   │   └── components/
│   │   │       └── DocumentTypeModal.tsx
│   │   ├── verification/
│   │   │   └── VerificationQueuePage.tsx # HR Adjudication queue (verify/reject modals)
│   │   ├── compliance/
│   │   │   └── ComplianceMonitoringPage.tsx # Missing, expired, expiring-soon tabs
│   │   │                                    # Batch recalculate action
│   │   ├── expiry/
│   │   │   └── ExpiryManagementPage.tsx # Validity lifecycle with 15/30/60/90 day window
│   │   ├── notifications/
│   │   │   └── NotificationsPage.tsx    # Organization alerts & reminder trigger sweep
│   │   ├── reports/
│   │   │   └── ReportsPage.tsx          # Executive narrative, department register, CSV export
│   │   ├── settings/
│   │   │   └── SettingsPage.tsx         # Diagnostics, active session, policy thresholds
│   │   └── error/
│   │       ├── ForbiddenPage.tsx        # 403 Access Restricted
│   │       └── NotFoundPage.tsx         # 404 Not Found
│   ├── services/             # Type-safe Axios API services
│   │   ├── api.client.ts
│   │   ├── auth.service.ts
│   │   ├── employee.service.ts
│   │   ├── document.service.ts
│   │   ├── verification.service.ts
│   │   ├── compliance.service.ts
│   │   ├── dashboard.service.ts
│   │   └── notification.service.ts
│   ├── types/                # Strict TypeScript interfaces matching backend models
│   ├── utils/
│   │   ├── cn.ts             # Tailwind class merging utility
│   │   └── formatters.ts     # Date, time, file size, status badge formatters
│   ├── App.tsx               # Main Router setup with Protected Routes
│   ├── main.tsx              # Application entrypoint
│   └── index.css             # Tailwind v4 directives & One UI design styles
├── tailwind.config.js        # Theme extensions (colors, border-radius, shadows)
├── postcss.config.js         # PostCSS configuration
├── vite.config.ts            # Vite bundler configuration with /api reverse proxy
└── package.json
```

---

### 4. Complete Frontend-to-Backend API Mapping

All frontend service calls route through `/api/*` which Vite proxies to `http://127.0.0.1:5000` without any cross-origin friction.

| Module | HTTP Method | Endpoint | Frontend Page & Purpose |
| :--- | :--- | :--- | :--- |
| **Auth** | `POST` | `/api/auth/login` | `LoginPage.tsx` – Authenticates user and stores JWT |
| **Auth** | `GET` | `/api/auth/me` | `AuthContext.tsx` – Validates session and fetches user role |
| **Employees** | `GET` | `/api/employees` | `EmployeeListPage.tsx` – Search, filter by dept/status, paginate |
| **Employees** | `POST` | `/api/employees` | `EmployeeFormModal.tsx` – Onboard new employee record |
| **Employees** | `GET` | `/api/employees/:id` | `EmployeeDetailPage.tsx` – View complete profile & compliance dossier |
| **Employees** | `PUT` | `/api/employees/:id` | `EmployeeFormModal.tsx` – Update employee personnel info |
| **Employees** | `DELETE`| `/api/employees/:id` | `EmployeeListPage.tsx` – Deactivate employee record |
| **Doc Types** | `GET` | `/api/document-types` | `DocumentMasterPage.tsx` – List corporate document standards |
| **Doc Types** | `POST` | `/api/document-types` | `DocumentTypeModal.tsx` – Define new mandatory/optional document |
| **Doc Types** | `PUT` | `/api/document-types/:id` | `DocumentTypeModal.tsx` – Update validity period or status |
| **Documents** | `POST` | `/api/documents/upload` | `DocumentUploadModal.tsx` – Multipart file upload with expiry date |
| **Documents** | `GET` | `/api/documents/employee/:id` | `EmployeeDetailPage.tsx` – List submitted documents for employee |
| **Documents** | `GET` | `/api/documents/:id` | `DocumentListPage.tsx` – Document details & verification history |
| **Documents** | `GET` | `/api/documents/:id/download` | `DocumentListPage.tsx` – Stream & download document blob |
| **Verification**| `GET` | `/api/documents/pending` | `VerificationQueuePage.tsx` – List documents pending review |
| **Verification**| `PUT` | `/api/documents/:id/review` | `VerificationQueuePage.tsx` – Mark document UNDER_REVIEW |
| **Verification**| `PUT` | `/api/documents/:id/verify` | `VerificationQueuePage.tsx` – Approve document with optional notes |
| **Verification**| `PUT` | `/api/documents/:id/reject` | `VerificationQueuePage.tsx` – Reject with mandatory reason |
| **Compliance** | `GET` | `/api/compliance/summary` | `ComplianceMonitoringPage.tsx` – High-level compliance stats |
| **Compliance** | `GET` | `/api/compliance/missing` | `ComplianceMonitoringPage.tsx` – Missing mandatory docs list |
| **Compliance** | `GET` | `/api/compliance/expired` | `ComplianceMonitoringPage.tsx` – Already expired docs list |
| **Compliance** | `GET` | `/api/compliance/expiring` | `ExpiryManagementPage.tsx` – Expiring within window |
| **Compliance** | `POST` | `/api/compliance/recalculate` | `ComplianceMonitoringPage.tsx` – Trigger organization-wide audit |
| **Dashboard** | `GET` | `/api/dashboard/overview` | `DashboardPage.tsx` – Executive summary KPIs & scores |
| **Dashboard** | `GET` | `/api/dashboard/departments`| `DashboardPage.tsx` – Department compliance metrics |
| **Dashboard** | `GET` | `/api/dashboard/report` | `ReportsPage.tsx` – Executive narrative & department breakdown |
| **Dashboard** | `GET` | `/api/dashboard/export-csv` | `ReportsPage.tsx` – Download CSV compliance dataset |
| **Notifications**| `GET` | `/api/notifications` | `NotificationsPage.tsx` – Paginated compliance alerts |
| **Notifications**| `PUT` | `/api/notifications/:id/read` | `NotificationsPage.tsx` – Mark single alert as READ |
| **Notifications**| `POST`| `/api/notifications/generate-reminders` | `NotificationsPage.tsx` – Dispatch automated reminders |
| **Diagnostics**| `GET` | `/api/health` | `SettingsPage.tsx` – Real-time service health check |

---

### 5. Running the Application

#### Step 1: Start the Python Flask Backend
In the root directory `C:\Users\sarth\week 2 project`:
```powershell
python run.py
```
*Backend will start on `http://127.0.0.1:5000`.*

#### Step 2: Start the React Frontend
In a separate terminal inside `frontend`:
```powershell
cd frontend
npm run dev
```
*Vite dev server will start on `http://localhost:5173` (or next available port).*

#### Step 3: Login Credentials
- **System Administrator:** `admin` / `AdminPassword123!` (Full Admin Privileges)
- **HR Officer:** `hr_officer` / `HROfficer123!` (HR Operations & Verification)
*(The login page includes convenient one-click autofill buttons for both roles).*
