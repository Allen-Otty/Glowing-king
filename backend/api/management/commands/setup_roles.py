from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand
from django.db.models import Q


ROLE_PERMISSIONS = {
    "Content Manager": ["category", "product", "farm", "article", "galleryitem", "event", "sitepage", "pagesection"],
    "Sales & Order Manager": ["order", "orderitem", "enquiry", "eventregistration"],
    "Extension Officer": ["farm", "farmvisitrequest", "enquiry"],
}


class Command(BaseCommand):
    help = "Create Ellfarm staff groups with least-privilege model permissions."

    def handle(self, *args, **options):
        for role, model_names in ROLE_PERMISSIONS.items():
            group, _ = Group.objects.get_or_create(name=role)
            permissions = Permission.objects.filter(
                content_type__app_label="api",
                content_type__model__in=model_names,
            ).filter(
                Q(codename__startswith="view_")
                | Q(codename__startswith="add_")
                | Q(codename__startswith="change_")
            )
            group.permissions.set(permissions)
            self.stdout.write(self.style.SUCCESS(f"Configured {role} ({permissions.count()} permissions)"))
        self.stdout.write("Create staff accounts separately and add each user to the appropriate group.")
