# Ellfarm Agri-Ventures API

Django REST Framework API for the Ellfarm website. The React/Vite frontend remains in the repository root; this backend is isolated in `backend/`.

## Stack
- Django 5.1 + Django REST Framework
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
python manage.py makemigrations api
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
- `POST /api/v1/orders/` — requires customer details and at least one active product
- `POST /api/v1/enquiries/`
- `POST /api/v1/farm-visits/`
- `POST /api/v1/event-registrations/`

Authentication: `POST /api/v1/auth/token/` and `POST /api/v1/auth/token/refresh/`.

## Security and launch notes
- Public users can read published catalogue/content and create submissions only. They cannot edit or list customer records.
- Staff manage records through Django Admin. Create named staff users and assign the minimum required permissions; do not share the superuser login.
- Set a unique random secret, DEBUG=False, explicit ALLOWED_HOSTS, CORS_ALLOWED_ORIGINS, CSRF_TRUSTED_ORIGINS and a managed PostgreSQL DATABASE_URL in production.
- Uploaded media needs persistent object storage before horizontal/ephemeral deployment.
- Add rate limiting, transactional email/WhatsApp delivery, M-Pesa Daraja payment verification, backups and monitoring before accepting live orders or payments.
- All current product/farm data must be reviewed and entered by Ellfarm; no unverified prices, locations, certifications or claims are seeded.
