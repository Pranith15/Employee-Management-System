import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create the initial deployment admin if it does not exist"

    def handle(self, *args, **options):
        email = os.getenv("DJANGO_ADMIN_EMAIL")
        password = os.getenv("DJANGO_ADMIN_PASSWORD")
        first_name = os.getenv("DJANGO_ADMIN_FIRST_NAME")
        last_name = os.getenv("DJANGO_ADMIN_LAST_NAME")

        if not all((email, password, first_name, last_name)):
            self.stdout.write("Admin creation skipped: credentials not configured.")
            return

        email = email.strip()
        first_name = first_name.strip()
        last_name = last_name.strip()
        if not all((email, first_name, last_name)):
            self.stdout.write("Admin creation skipped: credentials not configured.")
            return

        User = get_user_model()

        # Treat differently-cased email addresses as the same account, and never
        # change an existing user's password or other account fields.
        if User.objects.filter(email__iexact=email).exists():
            self.stdout.write("Admin account already exists. No changes made.")
            return

        User.objects.create_superuser(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role="ADMIN",
            is_active=True,
        )

        self.stdout.write(self.style.SUCCESS("Deployment admin created successfully."))
