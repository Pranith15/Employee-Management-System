from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from apps.employees.models import EmployeeProfile
from apps.leave_management.models import LeaveType, LeaveBalance, LeaveRequest
from datetime import date

User = get_user_model()

class LeaveManagementTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            email='admin_leave@ems.com',
            password='password123',
            first_name='Admin',
            last_name='Boss',
            role='ADMIN',
            is_staff=True
        )
        self.user = User.objects.create_user(
            email='emp_leave@ems.com',
            password='password123',
            first_name='Charlie',
            last_name='Chaplin',
            role='EMPLOYEE'
        )
        self.profile = EmployeeProfile.objects.create(
            user=self.user,
            employee_id='EMP-7777',
            position='Comedian',
            join_date=date(2026, 1, 1)
        )
        self.casual_type = LeaveType.objects.create(name='Casual Leave', code='CASUAL', default_days_per_year=12)
        self.balance = LeaveBalance.objects.create(
            employee=self.profile,
            leave_type=self.casual_type,
            year=2026,
            total_days=12,
            used_days=0,
            available_days=12
        )

    def test_apply_leave_success(self):
        self.client.force_authenticate(user=self.user)
        payload = {
            'leave_type': self.casual_type.id,
            'start_date': '2026-05-10',
            'end_date': '2026-05-12',
            'reason': 'Family gathering'
        }
        response = self.client.post('/api/leaves/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(LeaveRequest.objects.filter(employee=self.profile, status='PENDING').exists())

    def test_invalid_date_range(self):
        self.client.force_authenticate(user=self.user)
        payload = {
            'leave_type': self.casual_type.id,
            'start_date': '2026-05-15',
            'end_date': '2026-05-10', # end before start
            'reason': 'Time travel'
        }
        response = self.client.post('/api/leaves/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_admin_approve_decrements_balance(self):
        leave_req = LeaveRequest.objects.create(
            employee=self.profile,
            leave_type=self.casual_type,
            start_date=date(2026, 6, 1),
            end_date=date(2026, 6, 2),
            total_days=2,
            reason='Trip',
            status='PENDING'
        )
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(f'/api/leaves/{leave_req.id}/approve/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        leave_req.refresh_from_db()
        self.assertEqual(leave_req.status, 'APPROVED')

        self.balance.refresh_from_db()
        self.assertEqual(self.balance.used_days, 2)
        self.assertEqual(self.balance.available_days, 10)
