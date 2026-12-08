from unittest import mock

from django.contrib.auth import get_user_model
from django.core.management import call_command, get_commands
from django.test import TestCase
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


class DeployAdminCommandTests(TestCase):
    env = {
        "DJANGO_ADMIN_EMAIL": "deploy-admin@example.com",
        "DJANGO_ADMIN_PASSWORD": "deployment-secret-not-for-logs",
        "DJANGO_ADMIN_FIRST_NAME": "Deploy",
        "DJANGO_ADMIN_LAST_NAME": "Administrator",
    }

    def run_deploy_command(self, environment):
        from io import StringIO

        output = StringIO()
        with mock.patch.dict("os.environ", environment):
            call_command("create_deploy_admin", stdout=output)
        return output.getvalue()

    def test_command_is_discovered(self):
        self.assertIn("create_deploy_admin", get_commands())

    def test_missing_environment_values_skip_without_error(self):
        environment = {name: "" for name in self.env}
        output = self.run_deploy_command(environment)

        self.assertIn("skipped", output)
        self.assertFalse(User.objects.filter(email=self.env["DJANGO_ADMIN_EMAIL"]).exists())

    def test_existing_email_is_not_modified_or_duplicated(self):
        existing = User.objects.create_user(
            email=self.env["DJANGO_ADMIN_EMAIL"],
            password="original-password",
            first_name="Original",
            last_name="User",
            role="EMPLOYEE",
        )

        output = self.run_deploy_command(self.env)

        existing.refresh_from_db()
        self.assertEqual(User.objects.filter(email__iexact=self.env["DJANGO_ADMIN_EMAIL"]).count(), 1)
        self.assertTrue(existing.check_password("original-password"))
        self.assertEqual(existing.first_name, "Original")
        self.assertEqual(existing.last_name, "User")
        self.assertEqual(existing.role, "EMPLOYEE")
        self.assertNotIn(self.env["DJANGO_ADMIN_PASSWORD"], output)

    def test_new_account_has_admin_and_superuser_permissions_without_logging_password(self):
        output = self.run_deploy_command(self.env)

        admin = User.objects.get(email=self.env["DJANGO_ADMIN_EMAIL"])
        self.assertEqual(admin.role, "ADMIN")
        self.assertTrue(admin.is_active)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.check_password(self.env["DJANGO_ADMIN_PASSWORD"]))
        self.assertNotIn(self.env["DJANGO_ADMIN_PASSWORD"], output)
