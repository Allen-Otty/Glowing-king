# Elfarm Agro Ventures API

Django REST Framework API for the Elfarm website. The React/Vite frontend remains in the repository root; this backend is isolated in `backend/`.

## Stack
- Django 5.2 LTS + Django REST Framework
- PostgreSQL in deployed environments; SQLite is used automatically for local setup when DATABASE_URL is omitted
- JWT authentication for protected staff integrations
- Django Admin for staff content and order management

## Local setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env       # then set a strong DJANGO_SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py setup_roles
python manage.py runserver
```

API root: `http://127.0.0.1:8000/api/v1/`
Staff console: `http://127.0.0.1:8000/django-admin/`

## Public endpoints
- `GET /api/v1/categories/`
- `GET /api/v1/products/` and `GET /api/v1/products/{id}/`
- `GET /api/v1/farms/`
- `GET /api/v1/articles/`
- `GET /api/v1/gallery/`
- `GET /api/v1/events/`
- `GET /api/v1/pages/` — published page copy, SEO metadata and published sections
- `POST /api/v1/orders/` — requires customer details and at least one active product
- `POST /api/v1/enquiries/`
- `POST /api/v1/farm-visits/`
- `POST /api/v1/event-registrations/`

Authentication: `POST /api/v1/auth/token/` and `POST /api/v1/auth/token/refresh/`.

## Security and launch notes
- Public users can read published catalogue/content and create submissions only. They cannot edit or list customer records.
- Staff manage records through Django Admin. The Content Manager role includes website pages and sections. The Render start command refreshes role permissions after migrations. Create named staff users and assign the minimum required permissions; do not share the superuser login.
- Set a unique random secret, DEBUG=False, explicit ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS, CSRF_TRUSTED_ORIGINS and a managed PostgreSQL DATABASE_URL in production.
- Uploaded media needs persistent object storage before horizontal/ephemeral deployment.
- Add rate limiting, transactional email/WhatsApp delivery, M-Pesa Daraja payment verification, backups and monitoring before accepting live orders or payments.
- All current product/farm data must be reviewed and entered by Elfarm; no unverified prices, locations, certifications or claims are seeded.

## Secure staff launch checklist
- The public React /admin page is now a gateway, not a fake management interface. Set VITE_ADMIN_URL in the frontend deployment to the HTTPS backend URL ending /django-admin/. In local Vite development only, http://127.0.0.1:8000/django-admin/ is accepted.
- Create the first owner via python manage.py createsuperuser on the deployed backend; create named staff accounts and assign appropriate Django groups using setup_roles. Never commit passwords or create default users.
- Non-debug environments require a unique strong secret, explicit hosts and HTTPS. For a trusted HTTPS-terminating proxy configure DJANGO_TRUST_PROXY_HTTPS=True only if the provider strips incoming forwarding headers.
- Admin login is rate-limited per peer in the local Django cache; use shared cache and edge/IP-aware rate limiting before public production use, especially behind reverse proxies. JWT issuance and refresh are staff-only, throttled and short-lived. Add MFA/SSO before granting sensitive staff access.
- The database admin is functional when configured and migrated, but the public React catalogue remains static until the next integration phase. No live database or backend hosting is created by this change. Verify existing schema before applying generated migrations; review the committed baseline against any existing database before migration.
- Persistent media storage and backups must be configured before uploading business images or accepting live customer submissions.

## Staff photo library and live catalogue
After setting up and migrating the backend, sign in at /django-admin/ using a named staff account. Content Manager or owner can add Gallery items, choose a Website slot, upload a photo, add alternative text, and select Published. Most recently updated published photo for each slot appears through GET /api/v1/website-media/. Use Products to upload product-specific photos, set a nonnegative KES price or quote label, and mark products Active / Featured; the configured public website reads the published product catalogue directly. No products are automatically seeded.
Set VITE_API_URL to the backend HTTPS URL ending /api/v1 (no credentials); configure backend CORS_ALLOWED_ORIGINS to allow the actual frontend origin. Set VITE_ADMIN_URL to the backend /django-admin/ URL.
Photos are resized to max 1920px, re-encoded as WebP and metadata stripped on admin upload. Files are public marketing assets: even an unpublished file URL can be accessible in a public storage bucket. Do not upload personal/confidential records. Production needs a dedicated persistent public-read media bucket with server-only S3 credentials, restricted write permissions and an HTTPS public media base URL. Supabase-compatible example: use the project's S3 endpoint and server-side S3 credentials, with MEDIA_PUBLIC_BASE_URL=https://PROJECT_REF.supabase.co/storage/v1/object/public/BUCKET. Verify the provider endpoint, region, public bucket policy and credentials in the actual project before launch. No storage provider is provisioned here.
A committed initial migration baseline is included; CI checks it against the current models. Verify schema parity before applying it to an existing database; do not blindly fake or reapply migrations. Test deployment against a disposable database first. Local media serving is DEBUG-only. The frontend uses the static enquiry catalogue only when no API is configured; once configured, failed/empty API responses never fall back to stale stock or prices. Live quotation and enquiry submission is a separate phase; currently email only.

After the schema is verified, run `python manage.py seed_elfarm_catalogue` manually to create missing draft products and farm units based on the owner’s supplied details. It never changes existing records or publishes drafts. Review product names, images and prices, then activate approved records in Django Admin. This command has not been run on any live database.

## Preferred hosting
See [free deployment guide](../DEPLOY-FREE.md) for Neon, Cloudinary, Render and Cloudflare Pages. Production refuses ephemeral SQLite and local-only media storage.


## Editable website pages
Open Django Admin > Site pages. The initial migration creates page records for the homepage, About, Services, Farm Units, Catalogue, Knowledge Centre, Contact, Gallery, Events and service detail pages. Edit each page's eyebrow, heading, description, hero image, homepage buttons and SEO fields. Each page has inline, ordered sections (text, image + text, feature list, callout and CTA) with optional image uploads, bullet lists, background and links. Existing website layouts stay in place by default. To replace a page body with CMS-managed sections, edit the page, add or update the sections, then enable **Use CMS layout**. The homepage keeps its existing visual layout until that option is enabled. Public visitors can only read published pages and published sections; the public API is read-only.
