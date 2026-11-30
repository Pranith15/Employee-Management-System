from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from apps.departments.models import Department
from apps.employees.models import EmployeeProfile

User = get_user_model()

class EmployeeManagementTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            email='admin@ems.com',
            password='password123',
            first_name='Admin',
            last_name='User',
            role='ADMIN',
            is_staff=True
        )
        self.client.force_authenticate(user=self.admin)
        self.department = Department.objects.create(name='Technology', code='TECH')

    def test_create_employee(self):
        payload = {
            'first_name': 'Alice',
            'last_name': 'Smith',
            'email': 'alice@ems.com',
            'temporary_password': 'password123',
            'system_role': 'EMPLOYEE',
            'department': self.department.id,
            'position': 'Backend Engineer',
            'join_date': '2026-03-01',
            'basic_salary': 60000.00,
            'allowances': 5000.00,
            'deductions': 500.00,
        }
        response = self.client.post('/api/employees/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email='alice@ems.com').exists())
        self.assertTrue(EmployeeProfile.objects.filter(user__email='alice@ems.com').exists())

    def test_duplicate_email_validation(self):
        User.objects.create_user(email='existing@ems.com', password='password123', first_name='E', last_name='X')
        payload = {
            'first_name': 'Dup',
            'last_name': 'User',
            'email': 'existing@ems.com',
            'temporary_password': 'password123',
            'position': 'Analyst',
            'join_date': '2026-03-01',
        }
        response = self.client.post('/api/employees/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_employee_soft_delete(self):
        emp_user = User.objects.create_user(email='del@ems.com', password='password123', first_name='D', last_name='L')
        profile = EmployeeProfile.objects.create(
            user=emp_user,
            employee_id='EMP-9999',
            position='Intern',
            join_date='2026-01-01',
            employment_status='ACTIVE'
        )
        response = self.client.delete(f'/api/employees/{profile.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        profile.refresh_from_db()
        self.assertEqual(profile.employment_status, 'DELETED')
