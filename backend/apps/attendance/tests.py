from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from apps.employees.models import EmployeeProfile
from apps.attendance.models import Attendance
from datetime import date

User = get_user_model()

class AttendanceTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            email='att_user@ems.com',
            password='password123',
            first_name='Bob',
            last_name='Builder',
            role='EMPLOYEE'
        )
        self.profile = EmployeeProfile.objects.create(
            user=self.user,
            employee_id='EMP-8888',
            position='Civil Engineer',
            join_date=date(2026, 1, 1)
        )
        self.client.force_authenticate(user=self.user)

    def test_valid_clock_in(self):
        response = self.client.post('/api/attendance/clock-in/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        today = timezone.localdate()
        self.assertTrue(Attendance.objects.filter(employee=self.profile, date=today).exists())

    def test_duplicate_clock_in_prevention(self):
        self.client.post('/api/attendance/clock-in/')
        # Try clocking in a second time today
        response = self.client.post('/api/attendance/clock-in/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('already clocked in', response.data['error'])

    def test_invalid_clock_out_without_clock_in(self):
        response = self.client.post('/api/attendance/clock-out/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_clock_out_after_clock_in(self):
        self.client.post('/api/attendance/clock-in/')
        response = self.client.post('/api/attendance/clock-out/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        today = timezone.localdate()
        record = Attendance.objects.get(employee=self.profile, date=today)
        self.assertIsNotNone(record.check_out)
        self.assertIn(record.day_type, ['FULL_DAY', 'HALF_DAY'])
