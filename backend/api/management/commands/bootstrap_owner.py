import os
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

class Command(BaseCommand):
    help = "Optional one-time owner bootstrap on hosts without a free interactive shell. Never resets an existing account."
    @transaction.atomic
    def handle(self, *args, **kwargs):
        username = os.getenv("ELFARM_OWNER_USERNAME", "")
        password = os.getenv("ELFARM_OWNER_PASSWORD", "")
        email = os.getenv("ELFARM_OWNER_EMAIL", "")
        if not any((username, password, email)):
            return
        if not all((username, password, email)):
            raise CommandError("Provide all three owner bootstrap variables or remove all three.")
        User = get_user_model()
        if User.objects.filter(is_superuser=True).exists() or User.objects.filter(username=username).exists():
            self.stdout.write("Owner already exists; credentials unchanged. Remove bootstrap variables.")
            return
        user = User(username=username, email=email, is_staff=True, is_superuser=True)
        validate_password(password, user)
        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write("Owner created. Remove the one-time bootstrap variables from the hosting dashboard.")
