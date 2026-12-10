from django.db import DatabaseError
from .models import WebsiteSettings

def admin_branding(request):
    if not request.path.startswith("/django-admin/"):
        return {}
    try:
        record = WebsiteSettings.objects.filter(pk=1).first()
    except DatabaseError:
        return {}
    return {"website_brand": record}
