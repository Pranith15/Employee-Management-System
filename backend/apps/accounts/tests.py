from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()

class AuthenticationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            email='admin_test@example.com',
            password='password123',
            first_name='Admin',
            last_name='Tester',
            role='ADMIN',
            is_staff=True
        )
        self.employee = User.objects.create_user(
            email='emp_test@example.com',
            password='password123',
            first_name='Emp',
            last_name='Tester',
            role='EMPLOYEE'
        )

    def test_valid_login(self):
        response = self.client.post('/api/auth/login/', {
            'email': 'admin_test@example.com',
            'password': 'password123'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['role'], 'ADMIN')

    def test_invalid_login(self):
        response = self.client.post('/api/auth/login/', {
            'email': 'admin_test@example.com',
            'password': 'wrongpassword'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_refresh(self):
        login_res = self.client.post('/api/auth/login/', {
            'email': 'emp_test@example.com',
            'password': 'password123'
        }, format='json')
        refresh_token = login_res.data['refresh']

        ref_res = self.client.post('/api/auth/refresh/', {'refresh': refresh_token}, format='json')
        self.assertEqual(ref_res.status_code, status.HTTP_200_OK)
        self.assertIn('access', ref_res.data)

    def test_unauthorized_request(self):
        response = self.client.get('/api/dashboard/admin/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_role_based_access(self):
        # Employee attempting to access admin dashboard
        login_res = self.client.post('/api/auth/login/', {
            'email': 'emp_test@example.com',
            'password': 'password123'
        }, format='json')
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_res.data['access']}")
        response = self.client.get('/api/dashboard/admin/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
