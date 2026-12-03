from rest_framework.test import APITestCase
from .models import Category, Product


class PublicApiTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Animal feeds")
        self.product = Product.objects.create(
            name="Sample feed product",
            category=self.category,
            status=Product.Status.ACTIVE,
            price_label="Request a quote",
        )

    def test_public_catalogue_only_shows_active_products(self):
        response = self.client.get("/api/v1/products/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Sample feed product")

    def test_customer_can_submit_an_enquiry(self):
        response = self.client.post("/api/v1/enquiries/", {
            "name": "Test customer",
            "phone": "0700000000",
            "service": "Horticulture",
            "message": "Please contact me.",
        }, format="json")
        self.assertEqual(response.status_code, 201)

    def test_customer_can_submit_an_order_for_active_product(self):
        response = self.client.post("/api/v1/orders/", {
            "customer_name": "Test customer",
            "phone": "0700000000",
            "delivery_location": "Kisumu",
            "items": [{"product_id": self.product.id, "quantity": 2}],
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["items"][0]["quantity"], 2)


from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.test import Client, override_settings
from django.contrib.auth.models import Group
from rest_framework_simplejwt.tokens import RefreshToken


@override_settings(SECURE_SSL_REDIRECT=False)
class StaffAccessTests(APITestCase):
    def setUp(self):
        cache.clear()
        User = get_user_model()
        self.staff = User.objects.create_user(username="content-manager", password="Test-pass-4921!", is_staff=True)
        self.customer = User.objects.create_user(username="customer", password="Test-pass-4921!")
        call_command("setup_roles", verbosity=0)
        self.staff.groups.add(Group.objects.get(name="Content Manager"))

    def tearDown(self):
        cache.clear()

    def test_admin_requires_staff_login(self):
        self.assertEqual(self.client.get("/django-admin/").status_code, 302)
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get("/django-admin/").status_code, 302)

    def test_content_staff_can_manage_products_but_not_customer_enquiries(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get("/django-admin/api/product/").status_code, 200)
        self.assertEqual(self.client.get("/django-admin/api/enquiry/").status_code, 403)

    def test_token_requires_staff(self):
        response = self.client.post("/api/v1/auth/token/", {"username": "customer", "password": "Test-pass-4921!"}, format="json")
        self.assertEqual(response.status_code, 401)
        response = self.client.post("/api/v1/auth/token/", {"username": "content-manager", "password": "Test-pass-4921!"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)

    def test_refresh_rejects_nonstaff(self):
        token = str(RefreshToken.for_user(self.customer))
        response = self.client.post("/api/v1/auth/token/refresh/", {"refresh": token}, format="json")
        self.assertEqual(response.status_code, 401)

    def test_public_enquiries_cannot_be_listed(self):
        self.assertEqual(self.client.get("/api/v1/enquiries/").status_code, 405)
        self.assertEqual(self.client.get("/api/v1/orders/").status_code, 405)

    def test_public_enquiry_requires_contact(self):
        response = self.client.post("/api/v1/enquiries/", {"name": "Test", "message": "Hello"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_admin_login_throttle(self):
        client = Client()
        for _ in range(10):
            client.post("/django-admin/login/", {"username": "unknown", "password": "wrong"})
        self.assertEqual(client.post("/django-admin/login/", {"username": "unknown", "password": "wrong"}).status_code, 429)
