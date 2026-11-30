from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date, time
from apps.departments.models import Department
from apps.employees.models import EmployeeProfile
from apps.leave_management.models import LeaveType, LeaveBalance, LeaveRequest
from apps.attendance.models import Attendance
from apps.payroll.models import Payslip

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds database with initial departments, leave types, demo users, and records matching video.'

    def handle(self, *args, **options):
        self.stdout.write('Seeding EMS database...')

        # 1. Departments (10 departments to match video dashboard)
        dept_data = [
            ('Engineering', 'ENG', 'Software Engineering, DevOps, and Platform Infrastructure'),
            ('Marketing', 'MKT', 'Brand Strategy, Performance Marketing, and Growth'),
            ('Human Resources', 'HR', 'People Operations, Talent Acquisition, and Workplace Culture'),
            ('Finance', 'FIN', 'Corporate Finance, Accounting, and Payroll Operations'),
            ('Product Design', 'DES', 'User Experience, UI Design, and Product Research'),
            ('Operations', 'OPS', 'Business Operations, Logistics, and Administration'),
            ('Customer Success', 'CS', 'Customer Support, Account Management, and Client Relations'),
            ('Sales', 'SAL', 'Enterprise and Inbound Sales Development'),
            ('Quality Assurance', 'QA', 'Software Testing, Automation, and Release Quality'),
            ('Legal & Compliance', 'LGL', 'Corporate Compliance, Regulatory Affairs, and Contracts'),
        ]
        departments = {}
        for name, code, desc in dept_data:
            dept, _ = Department.objects.get_or_create(
                name=name,
                defaults={'code': code, 'description': desc}
            )
            departments[name] = dept
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(departments)} departments."))

        # 2. Leave Types
        leave_type_data = [
            ('Sick Leave', 'SICK', 'Paid leave for illness or medical recovery', 10),
            ('Casual Leave', 'CASUAL', 'Paid leave for personal matters or emergencies', 12),
            ('Annual Leave', 'ANNUAL', 'Paid annual holiday and vacation rest leaves', 15),
        ]
        leave_types = {}
        for name, code, desc, days in leave_type_data:
            lt, _ = LeaveType.objects.get_or_create(
                name=name,
                defaults={'code': code, 'description': desc, 'default_days_per_year': days}
            )
            leave_types[code] = lt
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(leave_types)} leave types."))

        # 3. Admin User
        admin_user, created = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'first_name': 'Admin',
                'last_name': 'User',
                'role': 'ADMIN',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created or not admin_user.check_password('admin123'):
            admin_user.set_password('admin123')
            admin_user.save()
        self.stdout.write(self.style.SUCCESS("Admin user ready: admin@example.com / admin123"))

        current_year = timezone.now().year

        # 4. Employee 1: John Doe (Engineering - Sr Developer)
        john_user, created = User.objects.get_or_create(
            email='john@example.com',
            defaults={
                'first_name': 'John',
                'last_name': 'Doe',
                'role': 'EMPLOYEE',
            }
        )
        if created or not john_user.check_password('employee123'):
            john_user.set_password('employee123')
            john_user.save()

        john_profile, _ = EmployeeProfile.objects.get_or_create(
            user=john_user,
            defaults={
                'employee_id': 'EMP-1001',
                'department': departments['Engineering'],
                'position': 'Sr Developer',
                'phone_number': '+1 555-0192',
                'bio': 'Full-stack software engineer specializing in React & Python systems.',
                'join_date': date(2026, 1, 15),
                'basic_salary': 50000.00,
                'allowances': 10000.00,
                'deductions': 1000.00,
                'employment_status': 'ACTIVE',
            }
        )

        # 5. Employee 2: Avinash Kr (Marketing Manager)
        avinash_user, created = User.objects.get_or_create(
            email='avinash@example.com',
            defaults={
                'first_name': 'Avinash',
                'last_name': 'Kr',
                'role': 'EMPLOYEE',
            }
        )
        if created or not avinash_user.check_password('employee123'):
            avinash_user.set_password('employee123')
            avinash_user.save()

        avinash_profile, _ = EmployeeProfile.objects.get_or_create(
            user=avinash_user,
            defaults={
                'employee_id': 'EMP-1002',
                'department': departments['Marketing'],
                'position': 'Marketing Manager',
                'phone_number': '+1 555-0183',
                'bio': 'Growth marketer and brand strategist.',
                'join_date': date(2026, 2, 1),
                'basic_salary': 45000.00,
                'allowances': 5000.00,
                'deductions': 500.00,
                'employment_status': 'ACTIVE',
            }
        )

        # 6. Employee 3: Avinash kr (DELETED Sr Developer - matching video card!)
        del_user, created = User.objects.get_or_create(
            email='avinash.archived@example.com',
            defaults={
                'first_name': 'Avinash',
                'last_name': 'kr',
                'role': 'EMPLOYEE',
                'is_active': False,
            }
        )
        if created:
            del_user.set_password('employee123')
            del_user.save()

        EmployeeProfile.objects.get_or_create(
            user=del_user,
            defaults={
                'employee_id': 'EMP-1003',
                'department': departments['Engineering'],
                'position': 'Sr Developer',
                'phone_number': '+1 555-0111',
                'join_date': date(2026, 1, 10),
                'basic_salary': 48000.00,
                'allowances': 4000.00,
                'deductions': 800.00,
                'employment_status': 'DELETED',
            }
        )

        # 7. Seed Leave Balances for John & Avinash
        for emp, used_casual in [(john_profile, 1), (avinash_profile, 0)]:
            for code, lt in leave_types.items():
                used = used_casual if code == 'CASUAL' else 0
                LeaveBalance.objects.get_or_create(
                    employee=emp,
                    leave_type=lt,
                    year=current_year,
                    defaults={
                        'total_days': lt.default_days_per_year,
                        'used_days': used,
                        'available_days': lt.default_days_per_year - used,
                    }
                )

        # 8. Seed Approved Leave Request (Matching Video: John Doe, CASUAL, Apr 02 - Apr 03, 2026)
        LeaveRequest.objects.get_or_create(
            employee=john_profile,
            leave_type=leave_types['CASUAL'],
            start_date=date(2026, 4, 2),
            end_date=date(2026, 4, 3),
            defaults={
                'total_days': 2,
                'reason': 'just a casual leave',
                'status': 'APPROVED',
                'reviewed_by': admin_user,
                'reviewed_at': timezone.now(),
            }
        )

        # 9. Seed Attendance for John Doe (Matching Video: Mar 31, 2026, 01:30 PM, In Progress, LATE)
        today = timezone.localdate()
        Attendance.objects.get_or_create(
            employee=john_profile,
            date=today,
            defaults={
                'check_in': time(13, 30, 0),
                'working_hours': 5.45,
                'status': 'LATE',
                'day_type': 'IN_PROGRESS',
            }
        )

        # 10. Seed Payslip (Matching Video: John Doe, March 2026, $50k basic, $10k allowances, $1k deductions, $59k net)
        Payslip.objects.get_or_create(
            employee=john_profile,
            month=3,
            year=2026,
            defaults={
                'basic_salary': 50000.00,
                'allowances': 10000.00,
                'deductions': 1000.00,
                'net_salary': 59000.00,
                'status': 'PAID',
                'payment_date': date(2026, 3, 31),
            }
        )

        self.stdout.write(self.style.SUCCESS("All seed data successfully injected!"))
