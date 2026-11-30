# QuickEMS - Enterprise Employee Management System

A production-grade, interactive, and responsive full-stack **Employee Management System (EMS)** engineered with **React.js**, **Tailwind CSS**, **Django REST Framework (DRF)**, **SimpleJWT**, and **MySQL**.

The user interface and workflows are pixel-accurately tailored to the reference application, featuring isolated **Admin** and **Employee** portals, automated attendance tracking with check-in/out, leave application & approval workflows, monthly payroll generation, and printable voucher/PDF payslip downloads.

---

## 📸 Architecture & Key Features

### 1. Dual Portal Gateway
- **Split-Screen Authentication (`/login`)**: High-contrast branded split layout with dedicated gateways for **Admin Portal** (`/login/admin`) and **Employee Portal** (`/login/employee`).
- **Security & Authorization**: Django REST Framework SimpleJWT with role-based authorization (`ADMIN`, `HR`, `EMPLOYEE`), object-level data isolation, and PBKDF2 SHA-256 password hashing.

### 2. Admin Portal
- **Dashboard (`/dashboard`)**: Real-time KPI statistic cards for **Total Employees**, **Departments**, **Today's Attendance**, and **Pending Leaves**.
- **Employee Directory (`/employees`)**: Searchable and department-filtered employee card grid with status badges (`ACTIVE`, `DELETED`), avatar initials, and a multi-section modal for onboarding new team members.
- **Leave Management (`/leave`)**: Administrative decision interface with real-time approval and rejection actions that automatically adjust employee leave balances.
- **Monthly Payroll (`/payslips`)**: Dedicated generation modal calculating net salaries (`Basic + Allowances - Deductions`) and printable payslip vouchers.
- **Settings (`/settings`)**: Public profile management and password update security panel.

### 3. Employee Portal
- **Dashboard (`/dashboard`)**: Personalized view with shift metrics (`Days Present`, `Pending Leaves`, `Latest Payslip`) and quick-action shortcuts (`Mark Attendance →`, `Apply for Leave`).
- **Attendance Tracker (`/attendance`)**: Live shift timer, automatic late detection (standard 09:30 AM arrival cutoff), duration calculator, and floating bottom-right `Clock In` / `Clock Out` toggle button.
- **Leave Requests (`/leave`)**: Visual leave balances (`Sick Leave`, `Casual Leave`, `Annual Leave`), overlapping leave detection, and request history.
- **My Payslips (`/payslips`)**: Personal payroll records with one-click printable payslip voucher formatted for browser printing / PDF export (`/print/payslips/:id`).
- **Profile Settings (`/settings`)**: Contact detail and bio customization.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React.js 18, Vite, Tailwind CSS, Lucide React, React Router DOM v6 |
| **Backend** | Python 3.13, Django 5.1, Django REST Framework, SimpleJWT, django-cors-headers |
| **Database** | MySQL 8.0+ (with PyMySQL / SQLite test fallback) |
| **Testing** | pytest, pytest-django, unittest |

---

## 📁 Repository Structure

```text
employee-management-system/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/         # Shared UI components & modals
│   │   ├── context/            # AuthContext & state providers
│   │   ├── layouts/            # AdminLayout & EmployeeLayout (Sidebars)
│   │   ├── pages/
│   │   │   ├── auth/           # Welcome, AdminLogin, EmployeeLogin
│   │   │   ├── admin/          # Admin Dashboard, Employees, Leave, Payslips, Settings
│   │   │   ├── employee/       # Employee Dashboard, Attendance, Leave, Payslips, Settings
│   │   │   └── print/          # Printable Payslip sheet
│   │   ├── routes/             # AppRoutes with role-based ProtectedRoute
│   │   ├── services/           # ApiService with automatic JWT token refresh
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── tailwind.config.js
│   ├── vite.config.js
│   └── package.json
│
├── backend/
│   ├── config/                 # Settings, URLs, WSGI, ASGI
│   ├── apps/
│   │   ├── accounts/           # Custom User model, Auth, Dashboard stats
│   │   ├── departments/        # Department CRUD & metrics
│   │   ├── employees/          # EmployeeProfile, onboarding transaction
│   │   ├── attendance/         # Clock In/Out & hour calculation engine
│   │   ├── leave_management/   # Types, Balances, Request lifecycle
│   │   ├── payroll/            # Monthly payroll, formula & voucher data
│   │   └── notifications/      # Alert dispatcher
│   ├── requirements.txt
│   ├── manage.py
│   └── .env.example
│
├── database/
│   ├── schema.sql              # Clean MySQL 8.0 DDL schema
│   └── seed.sql                # Default initial demo dataset
│
├── docs/
│   ├── API_DOCUMENTATION.md    # Complete RESTful endpoint contract
│   ├── DATABASE_DESIGN.md      # ER diagrams and data dictionary
│   └── SETUP_GUIDE.md          # Step-by-step installation instructions
│
├── PROJECT_PROGRESS.md
└── README.md
```

---

## 🚀 Quick Start Guide

### 1. Database Configuration
Ensure MySQL 8.0 is running and create the database:
```sql
CREATE DATABASE IF NOT EXISTS ems_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1 | Linux/macOS: source venv/bin/activate
pip install -r requirements.txt

# Run migrations & seed demo dataset
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data

# Start Django API server (port 8000)
python manage.py runserver
```

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
# Running on http://localhost:5173
```

---

## 🔑 Demo Credentials

| Role | Email | Password | Access Rights |
|---|---|---|---|
| **Administrator** | `admin@example.com` | `admin123` | Full control over employees, leave reviews, and payroll |
| **Employee (John Doe)** | `john@example.com` | `employee123` | Self-service attendance, leave applications, and payslips |
| **Employee (Avinash Kr)** | `avinash@example.com` | `employee123` | Marketing Manager profile and records |

---

## 🧪 Test Suite Execution

Run all automated unit and integration tests across all modules:
```bash
cd backend
python -m pytest apps -c pytest.ini
```
All 17 core test cases will run and report `PASSED`.
