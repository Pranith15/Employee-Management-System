# Database Design Specification

## 1. Overview
The **Employee Management System (EMS)** utilizes a highly normalized, scalable relational database built for **MySQL 8.0+**. All migrations and schema definitions are version-controlled through Django's ORM, with native constraints ensuring referential integrity and data protection.

---

## 2. Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o| EMPLOYEE_PROFILES : "has one profile"
    USERS ||--o{ NOTIFICATIONS : "receives"
    USERS ||--o{ ACTIVITY_LOGS : "triggers"
    USERS ||--o{ LEAVE_REQUESTS : "reviews"
    
    DEPARTMENTS ||--o{ EMPLOYEE_PROFILES : "employs"
    
    EMPLOYEE_PROFILES ||--o{ ATTENDANCE : "logs"
    EMPLOYEE_PROFILES ||--o{ LEAVE_BALANCES : "maintains"
    EMPLOYEE_PROFILES ||--o{ LEAVE_REQUESTS : "requests"
    EMPLOYEE_PROFILES ||--o{ PAYSLIPS : "receives"
    
    LEAVE_TYPES ||--o{ LEAVE_BALANCES : "categorizes"
    LEAVE_TYPES ||--o{ LEAVE_REQUESTS : "defines"

    USERS {
        bigint id PK
        string email UK
        string password
        string first_name
        string last_name
        enum role "ADMIN, HR, EMPLOYEE"
        boolean is_active
        datetime date_joined
    }

    DEPARTMENTS {
        bigint id PK
        string name UK
        string code UK
        text description
    }

    EMPLOYEE_PROFILES {
        bigint id PK
        bigint user_id FK,UK
        string employee_id UK
        bigint department_id FK
        string position
        string phone_number
        date join_date
        enum employment_status "ACTIVE, INACTIVE, DELETED"
        decimal basic_salary
        decimal allowances
        decimal deductions
    }

    ATTENDANCE {
        bigint id PK
        bigint employee_id FK
        date date
        time check_in
        time check_out
        decimal working_hours
        enum status "ON_TIME, LATE, ABSENT, HALF_DAY"
        enum day_type "FULL_DAY, HALF_DAY, IN_PROGRESS"
    }

    LEAVE_TYPES {
        bigint id PK
        string name UK
        string code UK
        int default_days_per_year
    }

    LEAVE_BALANCES {
        bigint id PK
        bigint employee_id FK
        bigint leave_type_id FK
        int year
        int total_days
        int used_days
        int available_days
    }

    LEAVE_REQUESTS {
        bigint id PK
        bigint employee_id FK
        bigint leave_type_id FK
        date start_date
        date end_date
        int total_days
        text reason
        enum status "PENDING, APPROVED, REJECTED, CANCELLED"
        bigint reviewed_by_id FK
    }

    PAYSLIPS {
        bigint id PK
        bigint employee_id FK
        int month
        int year
        decimal basic_salary
        decimal allowances
        decimal deductions
        decimal net_salary
        enum status "GENERATED, PAID"
        date payment_date
    }
```

---

## 3. Data Dictionary

### 3.1. `users`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique user account ID |
| `email` | VARCHAR(255) | UNIQUE, NOT NULL | Authentication username / email |
| `password` | VARCHAR(255) | NOT NULL | PBKDF2/Argon2 hashed password |
| `first_name` | VARCHAR(100) | NOT NULL | Given name |
| `last_name` | VARCHAR(100) | NOT NULL | Family name |
| `role` | ENUM | NOT NULL | `ADMIN`, `HR`, `EMPLOYEE` |
| `is_active` | BOOLEAN | DEFAULT TRUE | Account state |
| `date_joined` | DATETIME | NOT NULL | Timestamp of registration |

### 3.2. `departments`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Department ID |
| `name` | VARCHAR(150) | UNIQUE, NOT NULL | Human-readable name |
| `code` | VARCHAR(50) | UNIQUE, NOT NULL | Short code (e.g. `ENG`) |
| `description` | TEXT | NULL | Department objective / info |

### 3.3. `employee_profiles`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Profile record ID |
| `user_id` | BIGINT | UNIQUE, FK $\rightarrow$ `users.id` | Associated authentication user |
| `employee_id` | VARCHAR(50) | UNIQUE, NOT NULL | Organizational ID code (e.g. `EMP-1001`) |
| `department_id` | BIGINT | FK $\rightarrow$ `departments.id`, ON DELETE SET NULL | Assigned department |
| `position` | VARCHAR(150) | NOT NULL | Job title / designation |
| `phone_number` | VARCHAR(30) | NULL | Phone contact |
| `bio` | TEXT | NULL | Brief description / bio |
| `join_date` | DATE | NOT NULL | Company start date |
| `employment_status`| ENUM | NOT NULL | `ACTIVE`, `INACTIVE`, `DELETED` |
| `basic_salary` | DECIMAL(12,2) | DEFAULT 0.00 | Monthly base salary |
| `allowances` | DECIMAL(12,2) | DEFAULT 0.00 | Standard monthly allowances |
| `deductions` | DECIMAL(12,2) | DEFAULT 0.00 | Standard monthly deductions |

### 3.4. `attendance`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Attendance record ID |
| `employee_id` | BIGINT | FK $\rightarrow$ `employee_profiles.id` | Staff member |
| `date` | DATE | NOT NULL | Shift date |
| `check_in` | TIME | NULL | Timestamp of clock-in |
| `check_out` | TIME | NULL | Timestamp of clock-out |
| `working_hours` | DECIMAL(5,2) | DEFAULT 0.00 | Total duration in decimal hours |
| `status` | ENUM | NOT NULL | `ON_TIME`, `LATE`, `ABSENT`, `HALF_DAY` |
| `day_type` | ENUM | NOT NULL | `FULL_DAY`, `HALF_DAY`, `IN_PROGRESS` |
*Unique constraint:* `(employee_id, date)` prevents duplicate check-ins.

### 3.5. `leave_balances` & `leave_requests`
- `leave_balances` track annual entitlement per employee per year with `total_days`, `used_days`, and computed `available_days`.
- `leave_requests` track formal applications with start date, end date, reason, approval status (`PENDING`, `APPROVED`, `REJECTED`), and reviewer foreign key.

### 3.6. `payslips`
| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Payslip identifier |
| `employee_id` | BIGINT | FK $\rightarrow$ `employee_profiles.id` | Staff member |
| `month` | INT | NOT NULL (1–12) | Calendar month |
| `year` | INT | NOT NULL | Calendar year |
| `basic_salary` | DECIMAL(12,2) | NOT NULL | Base remuneration |
| `allowances` | DECIMAL(12,2) | DEFAULT 0.00 | Additional allowances |
| `deductions` | DECIMAL(12,2) | DEFAULT 0.00 | Deductions applied |
| `net_salary` | DECIMAL(12,2) | NOT NULL | Computed net salary |
| `status` | ENUM | DEFAULT 'GENERATED' | `GENERATED`, `PAID` |
*Unique constraint:* `(employee_id, month, year)` prevents duplicate payroll generation for the same billing cycle.
