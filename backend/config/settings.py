import os
from datetime import timedelta
from django.core.exceptions import ImproperlyConfigured
from pathlib import Path
from urllib.parse import urlsplit
import dj_database_url
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
DEBUG = os.getenv("DJANGO_DEBUG", "False").lower() == "true"
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "")
if not DEBUG and (len(SECRET_KEY) < 50 or SECRET_KEY.startswith(("unsafe-", "replace-with-")) or len(set(SECRET_KEY)) < 10):
    raise ImproperlyConfigured("Set a unique DJANGO_SECRET_KEY of at least 50 characters in non-debug environments.")
if DEBUG and not SECRET_KEY:
    SECRET_KEY = "unsafe-development-only-key-not-for-production"
ALLOWED_HOSTS = [host.strip() for host in os.getenv("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if host.strip()]
if os.getenv("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(os.environ["RENDER_EXTERNAL_HOSTNAME"])

INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "corsheaders", "rest_framework", "rest_framework_simplejwt",
    "api.apps.ApiConfig",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "api.security.AdminLoginThrottleMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.debug", "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth", "django.contrib.messages.context_processors.messages",
        "api.branding.admin_branding",
    ]},
}]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

if not DEBUG and not os.getenv("DATABASE_URL"):
    raise ImproperlyConfigured("Production requires DATABASE_URL; ephemeral SQLite is disabled.")
DATABASES = {"default": dj_database_url.config(
    default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
    conn_max_age=60,
    conn_health_checks=True,
)}
if not DEBUG and DATABASES["default"]["ENGINE"] != "django.db.backends.postgresql":
    raise ImproperlyConfigured("Production requires PostgreSQL.")
if not DEBUG:
    DATABASES["default"]["OPTIONS"]["sslmode"] = "require"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en-ke"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Public frontend origin for Django Admin's View Site link and the API CORS allowlist.
FRONTEND_URL = os.getenv("FRONTEND_URL", "https://ellfarm-agri-ventures.vercel.app" if not DEBUG else "").strip().rstrip("/")
if FRONTEND_URL:
    try:
        frontend = urlsplit(FRONTEND_URL)
        valid_scheme = frontend.scheme == "https" or (
            DEBUG and frontend.scheme == "http" and frontend.hostname in {"localhost", "127.0.0.1"}
        )
        if not valid_scheme or not frontend.hostname or frontend.username or frontend.password or frontend.path or frontend.query or frontend.fragment:
            raise ValueError("Invalid frontend origin")
        frontend.port  # Validate port syntax.
    except ValueError as exc:
        raise ImproperlyConfigured("FRONTEND_URL must be a valid HTTPS website origin without a path or credentials.") from exc

CORS_ALLOWED_ORIGINS = [origin.strip() for origin in os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:5173").split(",") if origin.strip()]
if FRONTEND_URL and FRONTEND_URL not in CORS_ALLOWED_ORIGINS:
    CORS_ALLOWED_ORIGINS.append(FRONTEND_URL)
CSRF_TRUSTED_ORIGINS = [origin.strip() for origin in os.getenv("CSRF_TRUSTED_ORIGINS", "http://localhost:5173").split(",") if origin.strip()]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticatedOrReadOnly"],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 20,
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {"anon": "30/hour", "public_content": "600/min", "user": "1000/day", "staff_login": "5/min", "token_refresh": "20/min"},
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
}
SIMPLE_JWT = {"ACCESS_TOKEN_LIFETIME": timedelta(minutes=10), "REFRESH_TOKEN_LIFETIME": timedelta(hours=8)}
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# HTTPS settings must only trust a proxy header when the hosting proxy strips client-supplied values.
if os.getenv("DJANGO_TRUST_PROXY_HTTPS", "False").lower() == "true":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_REFERRER_POLICY = "same-origin"
SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0
SESSION_COOKIE_AGE = 8 * 60 * 60
DATA_UPLOAD_MAX_MEMORY_SIZE = 2 * 1024 * 1024
DATA_UPLOAD_MAX_NUMBER_FIELDS = 1000
if not DEBUG and ("*" in ALLOWED_HOSTS or not ALLOWED_HOSTS):
    raise ImproperlyConfigured("Use explicit DJANGO_ALLOWED_HOSTS in production.")

# Public marketing media only. Use a separate public-read bucket; never upload confidential records.
# S3 credentials remain server-side. Local filesystem is suitable for development only.
if os.getenv("MEDIA_S3_BUCKET"):
    endpoint = os.environ["MEDIA_S3_ENDPOINT"]
    from urllib.parse import urlsplit
    MEDIA_PUBLIC_BASE_URL = os.environ["MEDIA_PUBLIC_BASE_URL"].rstrip("/")
    for value in (endpoint, MEDIA_PUBLIC_BASE_URL):
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ImproperlyConfigured("Media storage requires HTTPS endpoints without credentials, query or fragment.")
    STORAGES["default"] = {
        "BACKEND": "api.storage.PublicMarketingStorage",
        "OPTIONS": {
            "bucket_name": os.environ["MEDIA_S3_BUCKET"],
            "endpoint_url": endpoint,
            "access_key": os.environ["MEDIA_S3_ACCESS_KEY"],
            "secret_key": os.environ["MEDIA_S3_SECRET_KEY"],
            "region_name": os.getenv("MEDIA_S3_REGION", "us-east-1"),
            "addressing_style": "path",
            "default_acl": None,
            "file_overwrite": False,
            "querystring_auth": False,
            "url_protocol": "https:",
        },
    }

# Cloudinary is the preferred free-tier public image provider.
if os.getenv("CLOUDINARY_URL"):
    if os.getenv("MEDIA_S3_BUCKET"):
        raise ImproperlyConfigured("Choose a single media provider.")
    STORAGES["default"] = {"BACKEND": "api.cloudinary_storage.ElfarmCloudinaryStorage"}
elif not DEBUG and not os.getenv("MEDIA_S3_BUCKET"):
    raise ImproperlyConfigured("Configure persistent media storage before production deployment.")
