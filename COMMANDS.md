# How to Run the Project (Environment, Backend & Frontend)

---

## 1. Environment Setup

### Step 1: Create and Activate Virtual Environment
Open **PowerShell** or **Command Prompt** in the project root directory:
```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.\.venv\Scripts\activate
```

### Step 2: Install Backend Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Environment Configuration (.env)
The `.env` file is already created in the project root. If needed, you can copy from `.env.example`:
```bash
# Default settings inside .env:
FLASK_APP=run.py
FLASK_ENV=development
HOST=127.0.0.1
PORT=9031
SECRET_KEY=default-secret-key-change-in-prod
JWT_SECRET_KEY=default-jwt-secret-key-change-in-prod
DATABASE_URL=sqlite:///instance/compliance_system.db
```

---

## 2. Backend (Flask REST API)

In the same terminal (with `.venv` activated):

### Step 1: Initialize Database & Seed Master Data
```bash
python run.py init-db
```
*(Creates the database tables and default admin/HR accounts).*

### Step 2: Seed Demo Employees (Optional but Recommended)
```bash
python run.py seed-demo
```
*(Seeds 6 sample employees and demo document files for testing).*

### Step 3: Start the Backend Server
```bash
python run.py
```
> **Backend runs at:** `http://127.0.0.1:9031`

---

## 3. Frontend (React + TypeScript + Tailwind)

Open a **NEW (second) terminal** window in the project root:

### Step 1: Navigate to Frontend Directory
```bash
cd frontend
```

### Step 2: Install Frontend Dependencies (First Time Only)
```bash
npm install
```

### Step 3: Start the Frontend UI
```bash
npm run dev
```
> **Frontend runs at:** `http://localhost:9030`

---

## Default Login Credentials

Open `http://localhost:9030` in your browser and log in with:

- **Admin Account:**
  - **Username:** `admin`
  - **Password:** `AdminPassword123!`
- **HR Account:**
  - **Username:** `hr_officer`
  - **Password:** `HROfficer123!`
