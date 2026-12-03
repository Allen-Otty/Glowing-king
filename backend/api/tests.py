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
