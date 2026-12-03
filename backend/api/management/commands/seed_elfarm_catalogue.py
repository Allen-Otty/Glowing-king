from django.core.management.base import BaseCommand
from django.db import transaction
from api.models import Category, Product, Farm

CATALOGUE = {
    "Farm inputs": ["Animal feeds", "Seeds", "Fertilizers"],
    "Horticulture": ["Fruit trees & seedlings", "African leafy vegetables"],
    "Livestock": ["Pigs", "Indigenous poultry", "Dairy goats", "Rabbits"],
}
FARMS = [
    ("piggery", "Piggery unit", "Livestock"),
    ("indigenous-poultry", "Indigenous poultry unit", "Livestock"),
    ("dairy-goats", "Dairy goat unit", "Livestock"),
    ("rabbits", "Rabbit unit", "Livestock"),
    ("horticulture", "Horticulture unit", "Horticulture"),
]

class Command(BaseCommand):
    help = "Create missing draft catalogue and farm records from the owner-provided business description. Does not overwrite existing records or publish them."

    @transaction.atomic
    def handle(self, *args, **options):
        count = 0
        for category_name, names in CATALOGUE.items():
            category, _ = Category.objects.get_or_create(name=category_name)
            for name in names:
                from django.utils.text import slugify
                _, created = Product.objects.get_or_create(slug=slugify(name), defaults={
                    "name": name, "category": category, "price_label": "Request a quote",
                    "status": Product.Status.DRAFT,
                })
                count += int(created)
        for slug, name, kind in FARMS:
            _, created = Farm.objects.get_or_create(slug=slug, defaults={
                "name": name, "farm_type": kind, "county": "Vihiga",
                "address": "Luanda, Vihiga County, Kenya", "status": Farm.Status.DRAFT,
            })
            count += int(created)
        self.stdout.write(self.style.SUCCESS(f"Created {count} missing draft records; existing records unchanged."))
