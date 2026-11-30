from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from apps.employees.models import EmployeeProfile
from apps.payroll.models import Payslip
from datetime import date

User = get_user_model()

class PayrollTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            email='admin_pay@ems.com',
            password='password123',
            first_name='Payroll',
            last_name='Admin',
            role='ADMIN',
            is_staff=True
        )
        self.emp1 = User.objects.create_user(
            email='emp1@ems.com',
            password='password123',
            first_name='David',
            last_name='Miller',
            role='EMPLOYEE'
        )
        self.profile1 = EmployeeProfile.objects.create(
            user=self.emp1,
            employee_id='EMP-5555',
            position='Manager',
            join_date=date(2026, 1, 1),
            basic_salary=70000.00,
            allowances=10000.00,
            deductions=2000.00
        )
        self.emp2 = User.objects.create_user(
            email='emp2@ems.com',
            password='password123',
            first_name='Eve',
            last_name='Adams',
            role='EMPLOYEE'
        )
        self.profile2 = EmployeeProfile.objects.create(
            user=self.emp2,
            employee_id='EMP-6666',
            position='Designer',
            join_date=date(2026, 1, 1),
            basic_salary=40000.00
        )

    def test_generate_payslip_and_net_salary(self):
        self.client.force_authenticate(user=self.admin)
        payload = {
            'employee': self.profile1.id,
            'month': 5,
            'year': 2026,
            'basic_salary': 70000.00,
            'allowances': 10000.00,
            'deductions': 2000.00
        }
        response = self.client.post('/api/payslips/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        payslip = Payslip.objects.get(employee=self.profile1, month=5, year=2026)
        # 70,000 + 10,000 - 2,000 = 78,000
        self.assertEqual(float(payslip.net_salary), 78000.00)

    def test_employee_payslip_isolation(self):
        # Admin creates payslip for Emp1
        payslip1 = Payslip.objects.create(
            employee=self.profile1,
            month=4,
            year=2026,
            basic_salary=70000.00,
            allowances=10000.00,
            deductions=2000.00,
            status='PAID'
        )

        # Authenticate as Emp2
        self.client.force_authenticate(user=self.emp2)
        # Emp2 tries to access Emp1's payslip - should be forbidden or not found (preventing access)
        response = self.client.get(f'/api/payslips/{payslip1.id}/')
        self.assertIn(response.status_code, [status.HTTP_403_FORBIDDEN, status.HTTP_404_NOT_FOUND])
