# API Documentation - QuickEMS

Base URL: `http://localhost:8000/api`  
Authentication: `Bearer <JWT Access Token>`

---

## 1. Authentication Endpoints (`/api/auth/`)

### 1.1. Login (Token Obtain)
- **POST** `/api/auth/login/`
- **Request Body:**
```json
{
  "email": "admin@example.com",
  "password": "admin123"
}
```
- **Response (200 OK):**
```json
{
  "access": "<access_token>",
  "refresh": "<refresh_token>",
  "user": {
    "id": 1,
    "email": "admin@example.com",
    "first_name": "Admin",
    "last_name": "User",
    "role": "ADMIN",
    "profile": {
      "position": "Administrator",
      "department": null
    }
  }
}
```

### 1.2. Token Refresh
- **POST** `/api/auth/refresh/`
- **Request Body:** `{ "refresh": "<refresh_token>" }`
- **Response (200 OK):** `{ "access": "<new_access_token>" }`

### 1.3. Profile Settings & Password Change
- **GET** `/api/auth/me/` - Retrieve current logged-in user profile
- **PATCH** `/api/auth/me/` - Update profile information (first_name, last_name, bio, phone)
- **POST** `/api/auth/change-password/` - Update password (`old_password`, `new_password`)

---

## 2. Admin Dashboard (`/api/dashboard/`)

### 2.1. Admin Statistics
- **GET** `/api/dashboard/admin/`
- **Access:** `ADMIN`, `HR`
- **Response (200 OK):**
```json
{
  "total_employees": 2,
  "departments_count": 10,
  "today_attendance": 1,
  "pending_leaves": 0
}
```

### 2.2. Employee Statistics
- **GET** `/api/dashboard/employee/`
- **Access:** `EMPLOYEE`
- **Response (200 OK):**
```json
{
  "days_present": 1,
  "pending_leaves": 0,
  "latest_payslip": 59000.00,
  "profile": {
    "name": "John Doe",
    "position": "Sr Developer",
    "department": "Engineering"
  }
}
```

---

## 3. Employee Management (`/api/employees/`)

- **GET** `/api/employees/` - List employees with filters (`?search=`, `?department=`, `?status=`)
- **POST** `/api/employees/` - Create new employee and account
- **GET** `/api/employees/{id}/` - Get employee profile details
- **PUT / PATCH** `/api/employees/{id}/` - Update employee profile
- **DELETE** `/api/employees/{id}/` - Soft-delete / deactivate employee

### Sample Employee Creation Payload (Matching Modal):
```json
{
  "first_name": "Sarah",
  "last_name": "Connor",
  "email": "sarah@example.com",
  "temporary_password": "password123",
  "system_role": "EMPLOYEE",
  "department": 1,
  "position": "DevOps Engineer",
  "phone_number": "+1 555-0199",
  "join_date": "2026-04-01",
  "bio": "Cloud platform specialist",
  "basic_salary": 60000.00,
  "allowances": 8000.00,
  "deductions": 1200.00
}
```

---

## 4. Attendance Management (`/api/attendance/`)

- **GET** `/api/attendance/` - Admin view of all employee attendance records
- **GET** `/api/attendance/my/` - Employee view of personal attendance history & metrics (`days_present`, `late_arrivals`, `avg_hours`)
- **POST** `/api/attendance/clock-in/` - Employee check-in for current day
- **POST** `/api/attendance/clock-out/` - Employee check-out and shift hour finalization

---

## 5. Leave Management (`/api/leaves/`)

- **GET** `/api/leaves/` - Admin list of all leave applications
- **GET** `/api/leaves/my/` - Employee list of personal applications + balances (Sick, Casual, Annual)
- **POST** `/api/leaves/` - Submit a new leave application
- **PATCH** `/api/leaves/{id}/approve/` - Admin approve leave request
- **PATCH** `/api/leaves/{id}/reject/` - Admin reject leave request
- **PATCH** `/api/leaves/{id}/cancel/` - Employee cancel pending request

---

## 6. Payroll & Payslips (`/api/payslips/`)

- **GET** `/api/payslips/` - Admin list of generated payslips
- **POST** `/api/payslips/` - Generate monthly payslip for an employee
- **GET** `/api/payslips/my/` - Employee personal payslip history
- **GET** `/api/payslips/{id}/` - Individual payslip breakdown for print view
