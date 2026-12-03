from urllib.parse import quote
from django.conf import settings
from storages.backends.s3 import S3Storage


class PublicMarketingStorage(S3Storage):
    """Public URL may include a provider-specific bucket path (e.g. Supabase)."""
    def url(self, name, parameters=None, expire=None, http_method=None):
        return settings.MEDIA_PUBLIC_BASE_URL + "/" + quote(name, safe="/")
