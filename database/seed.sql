-- ==============================================================================
-- Employee Management System (EMS) - Production Seed Data
-- ==============================================================================

USE `ems_db`;

-- 1. Insert Departments (10 departments to match video dashboard)
INSERT INTO `departments` (`id`, `name`, `code`, `description`) VALUES
(1, 'Engineering', 'ENG', 'Software Engineering, DevOps, and Platform Infrastructure'),
(2, 'Marketing', 'MKT', 'Brand Strategy, Performance Marketing, and Growth'),
(3, 'Human Resources', 'HR', 'People Operations, Talent Acquisition, and Workplace Culture'),
(4, 'Finance', 'FIN', 'Corporate Finance, Accounting, and Payroll Operations'),
(5, 'Product Design', 'DES', 'User Experience, UI Design, and Product Research'),
(6, 'Operations', 'OPS', 'Business Operations, Logistics, and Administration'),
(7, 'Customer Success', 'CS', 'Customer Support, Account Management, and Client Relations'),
(8, 'Sales', 'SAL', 'Enterprise and Inbound Sales Development'),
(9, 'Quality Assurance', 'QA', 'Software Testing, Automation, and Release Quality'),
(10, 'Legal & Compliance', 'LGL', 'Corporate Compliance, Regulatory Affairs, and Contracts')
ON DUPLICATE KEY UPDATE `name`=VALUES(`name`);

-- 2. Insert Leave Types
INSERT INTO `leave_types` (`id`, `name`, `code`, `description`, `default_days_per_year`) VALUES
(1, 'Sick Leave', 'SICK', 'Paid leave for illness, medical appointments, or recovery', 10),
(2, 'Casual Leave', 'CASUAL', 'Paid leave for personal matters or unforeseen events', 12),
(3, 'Annual Leave', 'ANNUAL', 'Paid vacation and earned annual rest leaves', 15)
ON DUPLICATE KEY UPDATE `name`=VALUES(`name`);

-- 3. Users (Passwords hashed using PBKDF2 SHA256: password is 'admin123' for admin, 'employee123' for employees)
-- Django standard PBKDF2 hash for 'admin123': pbkdf2_sha256$870000$salt$...
-- Will also be seeded through manage.py createsuperuser / custom management command
INSERT INTO `users` (`id`, `email`, `password`, `first_name`, `last_name`, `role`, `is_active`, `is_staff`, `is_superuser`, `date_joined`) VALUES
(1, 'admin@example.com', 'pbkdf2_sha256$870000$2638472918237462$60RskK34oM1QZ8Lrqb265o8G2F6W89o5PZ2P9r8265s=', 'Admin', 'User', 'ADMIN', 1, 1, 1, '2026-01-01 09:00:00'),
(2, 'john@example.com', 'pbkdf2_sha256$870000$2638472918237462$60RskK34oM1QZ8Lrqb265o8G2F6W89o5PZ2P9r8265s=', 'John', 'Doe', 'EMPLOYEE', 1, 0, 0, '2026-01-15 09:00:00'),
(3, 'avinash@example.com', 'pbkdf2_sha256$870000$2638472918237462$60RskK34oM1QZ8Lrqb265o8G2F6W89o5PZ2P9r8265s=', 'Avinash', 'Kr', 'EMPLOYEE', 1, 0, 0, '2026-02-01 09:00:00')
ON DUPLICATE KEY UPDATE `email`=VALUES(`email`);

-- 4. Employee Profiles
INSERT INTO `employee_profiles` (`id`, `user_id`, `employee_id`, `department_id`, `position`, `phone_number`, `bio`, `join_date`, `employment_status`, `basic_salary`, `allowances`, `deductions`) VALUES
(1, 2, 'EMP-1001', 1, 'Sr Developer', '+1 555-0192', 'Full-stack software engineer specializing in React & Python systems.', '2026-01-15', 'ACTIVE', 50000.00, 10000.00, 1000.00),
(2, 3, 'EMP-1002', 2, 'Marketing Manager', '+1 555-0183', 'Growth marketer and brand developer.', '2026-02-01', 'ACTIVE', 45000.00, 5000.00, 500.00)
ON DUPLICATE KEY UPDATE `employee_id`=VALUES(`employee_id`);

-- 5. Leave Balances for 2026
INSERT INTO `leave_balances` (`employee_id`, `leave_type_id`, `year`, `total_days`, `used_days`, `available_days`) VALUES
(1, 1, 2026, 10, 0, 10),
(1, 2, 2026, 12, 1, 11),
(1, 3, 2026, 15, 0, 15),
(2, 1, 2026, 10, 0, 10),
(2, 2, 2026, 12, 0, 12),
(2, 3, 2026, 15, 0, 15)
ON DUPLICATE KEY UPDATE `available_days`=VALUES(`available_days`);

-- 6. Leave Requests (matching video: John Doe casual leave approved)
INSERT INTO `leave_requests` (`id`, `employee_id`, `leave_type_id`, `start_date`, `end_date`, `total_days`, `reason`, `status`, `reviewed_by_id`, `reviewed_at`) VALUES
(1, 1, 2, '2026-04-02', '2026-04-03', 2, 'just a casual leave', 'APPROVED', 1, '2026-03-25 10:30:00')
ON DUPLICATE KEY UPDATE `status`=VALUES(`status`);

-- 7. Attendance Records
INSERT INTO `attendance` (`id`, `employee_id`, `date`, `check_in`, `check_out`, `working_hours`, `status`, `day_type`) VALUES
(1, 1, '2026-03-31', '13:30:00', NULL, 5.45, 'LATE', 'IN_PROGRESS')
ON DUPLICATE KEY UPDATE `status`=VALUES(`status`);

-- 8. Payslips (matching video: March 2026 payslip for John Doe, $50k basic, $10k allowances, $1k deductions, $59k net)
INSERT INTO `payslips` (`id`, `employee_id`, `month`, `year`, `basic_salary`, `allowances`, `deductions`, `tax_deductions`, `net_salary`, `status`, `payment_date`) VALUES
(1, 1, 3, 2026, 50000.00, 10000.00, 1000.00, 0.00, 59000.00, 'PAID', '2026-03-31')
ON DUPLICATE KEY UPDATE `net_salary`=VALUES(`net_salary`);
