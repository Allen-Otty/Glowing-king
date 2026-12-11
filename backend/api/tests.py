from rest_framework.test import APITestCase
from decimal import Decimal
from django.core.exceptions import ValidationError
from .models import Category, Product, SitePage, PageSection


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

    def test_public_catalogue_exposes_cms_managed_commerce_fields(self):
        self.product.sku = "FEED-001"
        self.product.regular_price = Decimal("300.00")
        self.product.sale_price = Decimal("200.00")
        self.product.availability = Product.Availability.IN_STOCK
        self.product.whatsapp_product_url = "https://wa.me/p/123456789/254719728383"
        self.product.save()
        response = self.client.get("/api/v1/products/")
        item = response.data["results"][0]
        self.assertEqual(item["sku"], "FEED-001")
        self.assertEqual(item["regular_price"], "300.00")
        self.assertEqual(item["sale_price"], "200.00")
        self.assertEqual(item["availability"], "in_stock")
        self.assertEqual(item["whatsapp_product_url"], "https://wa.me/p/123456789/254719728383")
        self.assertIn("image", item)

    def test_discounted_price_must_not_exceed_regular_price(self):
        self.product.regular_price = Decimal("200.00")
        self.product.sale_price = Decimal("250.00")
        with self.assertRaises(ValidationError):
            self.product.full_clean()

    def test_out_of_stock_product_cannot_be_ordered(self):
        self.product.availability = Product.Availability.OUT_OF_STOCK
        self.product.save()
        response = self.client.post("/api/v1/orders/", {
            "customer_name": "Test customer",
            "phone": "0700000000",
            "delivery_location": "Kisumu",
            "items": [{"product_id": self.product.id, "quantity": 1}],
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_public_site_pages_expose_only_published_sections_and_page_copy(self):
        page = SitePage.objects.get(slug="about")
        page.hero_tag = "ABOUT ELFARM"
        page.title = "Our story"
        page.description = "Our updated public introduction."
        page.seo_title = "About Elfarm"
        page.seo_description = "Learn about Elfarm."
        page.save()
        PageSection.objects.create(page=page, heading="Published section", body="Visible content.")
        PageSection.objects.create(page=page, heading="Draft section", body="Hidden content.", is_published=False)
        SitePage.objects.create(slug="draft-page", name="Draft page", title="Not public", is_published=False)
        response = self.client.get("/api/v1/pages/")
        self.assertEqual(response.status_code, 200)
        item = next(entry for entry in response.data["results"] if entry["slug"] == "about")
        self.assertEqual(item["title"], "Our story")
        self.assertEqual(item["seo_title"], "About Elfarm")
        headings = [section["heading"] for section in item["sections"]]
        self.assertIn("Published section", headings)
        self.assertNotIn("Draft section", headings)
        self.assertNotIn("draft-page", [entry["slug"] for entry in response.data["results"]])

    def test_public_site_pages_are_read_only(self):
        response = self.client.post("/api/v1/pages/", {"slug": "test", "name": "Test", "title": "Test"}, format="json")
        self.assertEqual(response.status_code, 405)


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
        self.assertEqual(self.client.get("/django-admin/api/sitepage/").status_code, 200)
        self.assertEqual(self.client.get("/django-admin/api/pagesection/").status_code, 200)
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

from io import BytesIO
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from .models import GalleryItem
from .media import normalize_photo, MediaForm

class WebsiteMediaTests(APITestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_published_slots_only_and_latest_selection(self):
        GalleryItem.objects.create(title="Draft", category="farm:piggery", image="gallery/draft.webp", is_published=False)
        GalleryItem.objects.create(title="Old", category="farm:piggery", image="gallery/old.webp", is_published=True)
        GalleryItem.objects.create(title="Current", category="farm:piggery", image="gallery/current.webp", alt_text="Pigs", is_published=True)
        GalleryItem.objects.create(title="Other", category="general", image="gallery/other.webp", is_published=True)
        response = self.client.get("/api/v1/website-media/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.data), {"farm:piggery"})
        self.assertTrue(response.data["farm:piggery"]["url"].endswith("/gallery/current.webp"))
        self.assertEqual(response.data["farm:piggery"]["alt"], "Pigs")
        self.assertEqual(self.client.post("/api/v1/website-media/", {}, format="json").status_code, 405)

    def test_photo_is_resized_and_reencoded(self):
        buf = BytesIO()
        Image.new("RGB", (2200, 1100), "green").save(buf, "PNG")
        result = normalize_photo(SimpleUploadedFile("farm.png", buf.getvalue(), content_type="image/png"))
        self.assertTrue(result.name.endswith(".webp"))
        with Image.open(result) as image:
            self.assertEqual(image.size, (1920, 960))
            self.assertEqual(image.format, "WEBP")

    def test_rejects_disguised_non_image(self):
        with self.assertRaises(ValidationError):
            normalize_photo(SimpleUploadedFile("farm.jpg", b"<html>not a photo</html>", content_type="image/jpeg"))

    def test_publication_requires_alt_and_photo(self):
        form = MediaForm(data={"title":"Photo","media_type":"image","website_slot":"farm:piggery","is_published":True})
        self.assertFalse(form.is_valid())
        self.assertIn("image", form.errors)
        self.assertIn("alt_text", form.errors)

class BootstrapCatalogueTests(APITestCase):
    def test_seed_is_idempotent_and_does_not_publish_or_overwrite(self):
        from .models import Farm
        call_command("seed_elfarm_catalogue", verbosity=0)
        self.assertEqual(Product.objects.count(), 9)
        self.assertEqual(Farm.objects.count(), 5)
        self.assertFalse(Product.objects.filter(status=Product.Status.ACTIVE).exists())
        product = Product.objects.get(slug="pigs")
        product.price_label = "Owner-edited label"
        product.save()
        call_command("seed_elfarm_catalogue", verbosity=0)
        product.refresh_from_db()
        self.assertEqual(Product.objects.count(), 9)
        self.assertEqual(Farm.objects.count(), 5)
        self.assertEqual(product.price_label, "Owner-edited label")

class HostingTests(APITestCase):
    def test_health_checks_database(self):
        self.assertEqual(self.client.get("/health/").json(), {"status":"ok"})

    def test_cloudinary_storage_upload_is_signed_and_nonoverwriting(self):
        from unittest.mock import patch
        from .cloudinary_storage import ElfarmCloudinaryStorage
        store = ElfarmCloudinaryStorage()
        photo = SimpleUploadedFile("farm.webp", b"image bytes", content_type="image/webp")
        with patch("api.cloudinary_storage.uploader.upload", return_value={"public_id":"elfarm/gallery/test"}) as upload:
            self.assertEqual(store._save("gallery/test.webp", photo), "gallery/test.webp")
            self.assertEqual(upload.call_args.kwargs["public_id"], "elfarm/gallery/test")
            self.assertFalse(upload.call_args.kwargs["overwrite"])

class PublicSiteNavigationTests(APITestCase):
    @override_settings(FRONTEND_URL="")
    def test_backend_root_without_frontend_returns_service_links(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["admin"], "/django-admin/")

    @override_settings(FRONTEND_URL="https://elfarm.example")
    def test_backend_root_redirects_to_configured_frontend(self):
        response = self.client.get("/?next=https://other.example")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "https://elfarm.example/")


class CmsDesignTests(APITestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_design_choices_round_trip_and_defaults(self):
        home = SitePage.objects.get(slug="home")
        self.assertEqual(home.hero_style, "panorama")
        self.assertEqual(home.hero_alignment, "left")
        self.assertEqual(home.hero_height, "full")
        home.hero_style = "slideshow"
        home.hero_alignment = "center"
        home.hero_height = "full"
        home.full_clean()
        home.save()
        PageSection.objects.create(page=home, section_type="cards", heading="Partners", bullets="Example | Description")
        PageSection.objects.create(page=home, section_type="accordion", heading="Questions", is_published=False)
        result = self.client.get("/api/v1/pages/")
        self.assertEqual(result.status_code, 200)
        payload = next(p for p in result.data["results"] if p["slug"] == "home")
        self.assertEqual((payload["hero_style"], payload["hero_alignment"], payload["hero_height"]), ("slideshow", "center", "full"))
        self.assertIn("cards", [s["section_type"] for s in payload["sections"]])
        self.assertNotIn("Questions", [s["heading"] for s in payload["sections"]])

    def test_slideshow_slots_do_not_expose_drafts(self):
        GalleryItem.objects.create(title="Slide 2", category="home:hero-slide-2", image="gallery/slide2.webp", is_published=True)
        GalleryItem.objects.create(title="Slide 3 draft", category="home:hero-slide-3", image="gallery/slide3.webp", is_published=False)
        result = self.client.get("/api/v1/website-media/")
        self.assertEqual(result.status_code, 200)
        self.assertIn("home:hero-slide-2", result.data)
        self.assertNotIn("home:hero-slide-3", result.data)

    def test_editorial_update_preserves_media_and_unrelated_sections(self):
        from importlib import import_module
        from types import SimpleNamespace
        from django.apps import apps
        from django.db import connection
        publish = import_module("api.migrations.0005_publish_ellfarm_content").publish_content
        home = SitePage.objects.get(slug="home")
        home.hero_image = "pages/owner-photo.webp"
        home.save()
        custom = PageSection.objects.create(page=home, sort_order=99, heading="Owner custom section")
        before = PageSection.objects.count()
        publish(apps, SimpleNamespace(connection=connection))
        home.refresh_from_db()
        self.assertEqual(home.hero_image.name, "pages/owner-photo.webp")
        self.assertEqual(home.hero_style, "panorama")
        self.assertTrue(home.use_cms_layout)
        self.assertTrue(PageSection.objects.filter(pk=custom.pk).exists())
        self.assertEqual(PageSection.objects.count(), before)
        self.assertTrue(home.sections.filter(bullets__contains="Ematete").exists())
        self.assertTrue(home.sections.filter(bullets__contains="NYOTA").exists())
        for slug in ("shop", "contact", "events", "gallery", "knowledge"):
            self.assertFalse(SitePage.objects.get(slug=slug).use_cms_layout)


class CmsPublishingAuditTests(APITestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_repeated_public_reads_do_not_exhaust_submission_throttle(self):
        for _ in range(40):
            response = self.client.get("/api/v1/pages/")
            self.assertEqual(response.status_code, 200)
            self.assertIn("no-store", response["Cache-Control"])
        response = self.client.post("/api/v1/enquiries/", {"name":"Test", "phone":"0700000000", "service":"Farm visit"}, format="json")
        self.assertEqual(response.status_code, 201)

    def test_page_changes_visible_on_next_api_request(self):
        home = SitePage.objects.get(slug="home")
        self.client.get("/api/v1/pages/")
        home.title = "Updated from CMS"
        home.save()
        section = PageSection.objects.create(page=home, heading="New published section", is_published=True)
        data = self.client.get("/api/v1/pages/").data["results"]
        item = next(p for p in data if p["slug"] == "home")
        self.assertEqual(item["title"], "Updated from CMS")
        self.assertIn("updated_at", item)
        self.assertIn(section.pk, [s["id"] for s in item["sections"]])
        section.is_published = False
        section.save()
        data = self.client.get("/api/v1/pages/").data["results"]
        self.assertNotIn(section.pk, [s["id"] for p in data if p["slug"] == "home" for s in p["sections"]])


@override_settings(SECURE_SSL_REDIRECT=False, FRONTEND_URL="https://ellfarm-agri-ventures.vercel.app")
class CmsAdminSaveTests(APITestCase):
    def setUp(self):
        from tempfile import TemporaryDirectory
        self.media_dir = TemporaryDirectory()
        self.addCleanup(self.media_dir.cleanup)
        storage = override_settings(MEDIA_ROOT=self.media_dir.name, STORAGES={
            "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
            "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
        })
        storage.enable()
        self.addCleanup(storage.disable)
        cache.clear()
        self.addCleanup(cache.clear)
        user = get_user_model().objects.create_superuser(username="cms-owner", email="owner@example.com", password="test-only-password")
        self.client.force_login(user)
        self.page = SitePage.objects.get(slug="about")
        self.url = f"/django-admin/api/sitepage/{self.page.pk}/change/"

    def payload(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        data = {}
        form = response.context["adminform"].form
        for name, field in form.fields.items():
            if name == "hero_image":
                continue
            value = form[name].value()
            if value is not None and value is not False:
                data[name] = "on" if value is True else value
        for inline in response.context["inline_admin_formsets"]:
            formset = inline.formset
            for field in formset.management_form:
                data[field.html_name] = field.value()
            for form in formset.initial_forms:
                for field in form:
                    value = field.value()
                    if field.name != "image" and value is not None and value is not False:
                        data[field.html_name] = "on" if value is True else value
        data["title"] = "About Ellfarm — saved through admin"
        data["_continue"] = "Save and continue editing"
        return data

    def photo(self):
        buffer = BytesIO()
        Image.new("RGB", (64, 64), "green").save(buffer, "PNG")
        return SimpleUploadedFile("farm.png", buffer.getvalue(), content_type="image/png")

    def test_real_admin_save_updates_public_api(self):
        data = self.payload()
        response = self.client.post(self.url, data, format="multipart")
        self.assertEqual(response.status_code, 302)
        self.page.refresh_from_db()
        self.assertEqual(self.page.title, data["title"])
        result = self.client.get("/api/v1/pages/")
        self.assertEqual(result.status_code, 200)
        published = next(row for row in result.data["results"] if row["slug"] == "about")
        self.assertEqual(published["title"], data["title"])

    def test_real_admin_save_with_image(self):
        data = self.payload()
        data["hero_image"] = self.photo()
        response = self.client.post(self.url, data, format="multipart")
        self.assertEqual(response.status_code, 302)
        self.page.refresh_from_db()
        self.assertEqual(self.page.title, data["title"])
        self.assertTrue(self.page.hero_image.name.endswith(".webp"))
        self.assertTrue(self.page.hero_image.storage.exists(self.page.hero_image.name))

    def test_remote_storage_failure_preserves_existing_page(self):
        from unittest.mock import patch
        original = self.page.title
        data = self.payload()
        data["hero_image"] = self.photo()
        with patch.object(SitePage._meta.get_field("hero_image").storage, "save", side_effect=OSError("storage unavailable")):
            response = self.client.post(self.url, data, format="multipart", follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The image could not be saved to media storage.")
        self.page.refresh_from_db()
        self.assertEqual(self.page.title, original)


@override_settings(SECURE_SSL_REDIRECT=False)
class WebsiteSettingsTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)

    def test_public_settings_are_read_only_and_fresh(self):
        from .models import WebsiteSettings
        record = WebsiteSettings.objects.get(pk=1)
        record.whatsapp_number = "254700000001"
        record.full_clean()
        record.save()
        response = self.client.get("/api/v1/website-settings/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["whatsapp_number"], "254700000001")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(self.client.post("/api/v1/website-settings/", {"whatsapp_number": "254700000002"}).status_code, 405)
        self.assertNotIn("password", response.data)

    def test_invalid_catalogue_number_and_colour_are_rejected(self):
        from .models import WebsiteSettings
        record = WebsiteSettings.objects.get(pk=1)
        record.catalogue_url = "https://wa.me/c/254700000002"
        record.primary_color = "red; background: url(x)"
        with self.assertRaises(ValidationError) as error:
            record.full_clean()
        self.assertIn("catalogue_url", error.exception.message_dict)
        self.assertIn("primary_color", error.exception.message_dict)

    def test_logo_form_retains_transparency(self):
        from .models import WebsiteSettings
        from .media import WebsiteSettingsForm
        from django.forms.models import model_to_dict
        record = WebsiteSettings.objects.get(pk=1)
        data = model_to_dict(record)
        buffer = BytesIO()
        Image.new("RGBA", (64, 64), (20, 80, 30, 0)).save(buffer, "PNG")
        upload = SimpleUploadedFile("logo.png", buffer.getvalue(), content_type="image/png")
        form = WebsiteSettingsForm(data=data, files={"logo": upload}, instance=record)
        self.assertTrue(form.is_valid(), form.errors)
        with Image.open(form.cleaned_data["logo"]) as image:
            self.assertEqual(image.format, "WEBP")
            self.assertEqual(image.convert("RGBA").getpixel((0, 0))[3], 0)

    def test_admin_updates_settings_without_rewriting_page_content(self):
        from .models import WebsiteSettings
        from django.forms.models import model_to_dict
        user = get_user_model().objects.create_superuser(username="settings-owner", password="test-password")
        self.client.force_login(user)
        record = WebsiteSettings.objects.get(pk=1)
        title = SitePage.objects.get(slug="home").title
        data = model_to_dict(record)
        for field in ("logo", "dark_logo", "favicon", "social_image"):
            data.pop(field, None)
        data["whatsapp_number"] = "+254 700 000 003"
        data["business_name"] = "Ellfarm Updated"
        data["_continue"] = "Save and continue editing"
        url = "/django-admin/api/websitesettings/1/change/"
        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url, data, format="multipart")
        self.assertEqual(response.status_code, 302)
        record.refresh_from_db()
        self.assertEqual(record.whatsapp_number, "254700000003")
        self.assertEqual(record.business_name, "Ellfarm Updated")
        self.assertEqual(SitePage.objects.get(slug="home").title, title)
        self.assertEqual(WebsiteSettings.objects.count(), 1)


@override_settings(SECURE_SSL_REDIRECT=False)
class StudioTests(APITestCase):
    def test_public_read_only_and_default_preserves_existing_design(self):
        from .models import WebsiteSettings
        record = WebsiteSettings.objects.get(pk=1)
        self.assertEqual(record.design_tokens, {})
        response = self.client.get("/api/v1/design/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["heading_font"], "Playfair Display")
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(self.client.post("/api/v1/design/", {}).status_code, 405)

    def test_authorized_publish_and_reset_preserve_business_data(self):
        from .models import WebsiteSettings
        from .studio import DEFAULTS
        user = get_user_model().objects.create_superuser(username="studio-owner", password="test-password")
        self.client.force_login(user)
        url = "/django-admin/studio/"
        self.assertEqual(self.client.get(url).status_code, 200)
        record = WebsiteSettings.objects.get(pk=1)
        number = record.whatsapp_number
        title = SitePage.objects.get(slug="home").title
        data = dict(DEFAULTS, heading_font="Georgia", body_size=18, card_columns=4)
        self.assertEqual(self.client.post(url, data, format="multipart").status_code, 302)
        record.refresh_from_db()
        self.assertEqual(record.design_tokens["heading_font"], "Georgia")
        self.assertEqual(record.whatsapp_number, number)
        self.assertEqual(SitePage.objects.get(slug="home").title, title)
        self.assertEqual(self.client.get("/api/v1/design/").json()["body_size"], 18)
        self.assertEqual(self.client.post(url, {"action": "reset"}, format="multipart").status_code, 302)
        record.refresh_from_db()
        self.assertEqual(record.design_tokens, {})

    def test_staff_without_permission_cannot_publish(self):
        from .studio import DEFAULTS
        user = get_user_model().objects.create_user(username="limited", password="test-password", is_staff=True)
        self.client.force_login(user)
        self.assertEqual(self.client.post("/django-admin/studio/", DEFAULTS, format="multipart").status_code, 403)

    def test_invalid_tokens_are_rejected(self):
        from .studio import DEFAULTS, DesignForm
        form = DesignForm(dict(DEFAULTS, heading_font="url(evil)", card_columns=99))
        self.assertFalse(form.is_valid())
        self.assertIn("heading_font", form.errors)
        self.assertIn("card_columns", form.errors)


@override_settings(SECURE_SSL_REDIRECT=False)
class VisualBuilderTests(APITestCase):
    def setUp(self):
        from .builder import snapshot, revision, draft_token
        self.page = SitePage.objects.create(slug="builder-test", name="Builder test", title="Preserve title", seo_title="Preserve SEO", use_cms_layout=True)
        self.section = PageSection.objects.create(page=self.page, heading="Original", button_url="/contact")
        self.other = SitePage.objects.create(slug="builder-other", name="Other")
        self.foreign = PageSection.objects.create(page=self.other, heading="Other")
        self.user = get_user_model().objects.create_superuser(username="builder-owner", password="test-password")
        self.client.force_login(self.user)
        self.url = f"/django-admin/studio/builder/{self.page.pk}/"
        self.rows = snapshot(self.page)
        self.token = revision(self.rows, True)
        self.draft_token = draft_token(self.page)

    def submit(self, action, rows=None, token=None):
        response = self.client.post(self.url, {"action":action,"rows":self.rows if rows is None else rows,"revision":token or self.token,"draft_token":self.draft_token,"use_cms_layout":True}, format="json")
        if response.status_code == 200:
            self.draft_token = response.json()["draft_token"]
        return response

    def test_draft_is_private_then_publish_preserves_existing_content(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.rows[0]["heading"] = "Edited"
        self.rows[0]["appearance"] = {"font":"Georgia","size":40}
        self.rows.append(dict(self.rows[0], id=None, heading="Duplicate"))
        self.assertEqual(self.submit("save").status_code, 200)
        self.section.refresh_from_db()
        self.assertEqual(self.section.heading, "Original")
        self.page.refresh_from_db()
        self.assertTrue(self.page.builder_draft)
        from .serializers import SitePageSerializer
        self.assertNotIn("builder_draft", SitePageSerializer(self.page).data)
        self.assertEqual(self.submit("publish").status_code, 200)
        self.page.refresh_from_db()
        self.section.refresh_from_db()
        self.assertEqual(self.section.heading, "Edited")
        self.assertEqual(self.section.button_url, "/contact")
        self.assertEqual(self.page.seo_title, "Preserve SEO")
        self.assertEqual(self.page.sections.count(), 2)
        self.assertEqual(self.page.builder_draft, {})
        self.assertEqual(self.section.appearance["size"], 40)

    def test_cross_page_ids_unsafe_urls_and_styles_rejected(self):
        for values in ({"id":self.foreign.pk},{"button_url":"javascript:alert(1)"},{"appearance":{"font":"url(evil)"}},{"image":"private/file.jpg"}):
            self.assertEqual(self.submit("save",[dict(self.rows[0],**values)]).status_code, 400)

    def test_stale_revision_and_permissions(self):
        self.assertEqual(self.submit("publish",token="stale").status_code, 409)
        limited = get_user_model().objects.create_user(username="builder-limited",password="test-password",is_staff=True)
        self.client.force_login(limited)
        self.assertEqual(self.submit("publish").status_code, 403)

    def test_removal_is_non_destructive_and_empty_layout_rejected(self):
        self.assertEqual(self.submit("publish",[]).status_code, 400)
        replacement = dict(self.rows[0],id=None,heading="Replacement")
        self.assertEqual(self.submit("publish",[replacement]).status_code, 200)
        self.section.refresh_from_db()
        self.assertFalse(self.section.is_published)
        self.assertEqual(self.page.sections.count(), 2)


@override_settings(SECURE_SSL_REDIRECT=False)
class GlobalComponentsTests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser(username="global-owner",password="test-password")
        self.client.force_login(self.user)
        self.page = SitePage.objects.create(slug="template-source",name="Source",title="Original")
        self.section = PageSection.objects.create(page=self.page,heading="Published",button_url="/contact")

    def test_global_publish_and_reset_preserve_whatsapp(self):
        from .models import WebsiteSettings
        record=WebsiteSettings.objects.get(pk=1)
        number=record.whatsapp_number
        url="/django-admin/studio/globals/"
        self.assertEqual(self.client.get(url).status_code,200)
        self.assertEqual(self.client.post(url,{"header":"compact","footer":"light","menu":"Contact | /contact\nCatalogue | /shop","footer_menu":"Home | /"},format="multipart").status_code,302)
        record.refresh_from_db()
        self.assertEqual(record.global_components["menu"][0],["Contact","/contact"])
        self.assertEqual(record.whatsapp_number,number)
        self.assertEqual(self.client.post(url,{"action":"reset"},format="multipart").status_code,302)
        record.refresh_from_db()
        self.assertEqual(record.global_components,{})

    def test_invalid_navigation_and_unauthorized_staff(self):
        from .global_components import clean_menu
        for path in ("javascript:alert(1)","/django-admin/","//example.org"):
            with self.assertRaises(ValidationError):
                clean_menu([["Bad",path]])
        limited=get_user_model().objects.create_user(username="global-limited",password="test-password",is_staff=True)
        self.client.force_login(limited)
        self.assertEqual(self.client.get("/django-admin/studio/globals/").status_code,403)
        self.assertEqual(self.client.get("/django-admin/studio/templates/").status_code,403)

    def test_capture_and_insert_are_private_and_non_destructive(self):
        from .models import SectionTemplate
        url="/django-admin/studio/templates/"
        self.assertEqual(self.client.get(url).status_code,200)
        self.assertEqual(self.client.post(url,{"action":"capture","page":self.page.pk,"name":"Reusable"},format="multipart").status_code,302)
        template=SectionTemplate.objects.get(name="Reusable")
        self.assertIsNone(template.rows[0]["id"])
        self.assertEqual(self.client.post(url,{"action":"apply","page":self.page.pk,"template":"saved:"+str(template.pk)},format="multipart").status_code,302)
        self.page.refresh_from_db()
        self.assertEqual(self.page.sections.count(),1)
        self.assertEqual(len(self.page.builder_draft["rows"]),2)
        self.assertEqual(self.page.builder_draft["rows"][0]["id"],self.section.pk)
        self.assertEqual(self.page.title,"Original")
        self.assertEqual(self.section.heading,"Published")


@override_settings(SECURE_SSL_REDIRECT=False)
class RevisionHistoryTests(APITestCase):
    def setUp(self):
        from .builder import snapshot, revision, draft_token
        self.page=SitePage.objects.create(slug="revision-test",name="Revision test",use_cms_layout=True)
        self.section=PageSection.objects.create(page=self.page,heading="Original")
        self.user=get_user_model().objects.create_superuser(username="revision-owner",password="test-password")
        self.client.force_login(self.user)
        self.url=f"/django-admin/studio/builder/{self.page.pk}/"
        self.rows=snapshot(self.page)
        self.payload={"rows":self.rows,"revision":revision(self.rows,True),"draft_token":draft_token(self.page),"use_cms_layout":True}

    def test_concurrent_draft_write_is_rejected(self):
        first=self.client.post(self.url,dict(self.payload,action="save"),format="json")
        self.assertEqual(first.status_code,200)
        self.assertEqual(self.client.post(self.url,dict(self.payload,action="save"),format="json").status_code,409)

    def test_publish_records_versions_and_restore_is_private(self):
        from .builder import draft_token
        from .models import PageRevision
        rows=[dict(self.rows[0],heading="Updated")]
        response=self.client.post(self.url,dict(self.payload,action="publish",rows=rows),format="json")
        self.assertEqual(response.status_code,200)
        prior=PageRevision.objects.get(page=self.page,action="before_publish")
        self.assertEqual(prior.actor,"revision-owner")
        self.page.refresh_from_db()
        self.assertEqual(self.client.post(self.url,{"action":"restore","restore_id":prior.pk,"draft_token":draft_token(self.page)},format="json").status_code,200)
        self.page.refresh_from_db()
        self.section.refresh_from_db()
        self.assertEqual(self.section.heading,"Updated")
        self.assertEqual(self.page.builder_draft["rows"][0]["heading"],"Original")

    def test_restore_cannot_access_another_page_revision(self):
        from .models import PageRevision
        other=SitePage.objects.create(slug="revision-other",name="Other")
        saved=PageRevision.objects.create(page=other,actor="owner",action="published")
        self.assertEqual(self.client.post(self.url,dict(self.payload,action="restore",restore_id=saved.pk),format="json").status_code,404)


@override_settings(SECURE_SSL_REDIRECT=False)
class ScheduledPublishingTests(APITestCase):
    def setUp(self):
        from .builder import snapshot, revision, draft_token
        from django.utils import timezone
        from datetime import timedelta
        self.page=SitePage.objects.create(slug="schedule-regression",name="Schedule",use_cms_layout=True)
        self.section=PageSection.objects.create(page=self.page,heading="Original")
        self.user=get_user_model().objects.create_superuser(username="schedule-owner",password="test-password")
        self.client.force_login(self.user)
        self.url=f"/django-admin/studio/builder/{self.page.pk}/"
        rows=snapshot(self.page)
        self.payload={"action":"schedule","rows":[dict(rows[0],heading="Scheduled")],"revision":revision(rows,True),"draft_token":draft_token(self.page),"use_cms_layout":True,"due_at":(timezone.now()+timedelta(hours=1)).isoformat()}

    def schedule(self):
        response=self.client.post(self.url,self.payload,format="json")
        self.assertEqual(response.status_code,200,response.content)
        return self.page.scheduled_releases.get()

    def make_due(self,release):
        from django.utils import timezone
        from datetime import timedelta
        release.due_at=timezone.now()-timedelta(seconds=1)
        release.save(update_fields=["due_at"])

    def test_due_release_publishes_once(self):
        from .management.commands.publish_due_pages import execute_release
        release=self.schedule()
        self.assertFalse(execute_release(release.pk))
        self.section.refresh_from_db()
        self.assertEqual(self.section.heading,"Original")
        self.make_due(release)
        self.assertTrue(execute_release(release.pk))
        self.assertFalse(execute_release(release.pk))
        self.section.refresh_from_db()
        self.assertEqual(self.section.heading,"Scheduled")

    def test_changed_draft_blocks_release(self):
        from .management.commands.publish_due_pages import execute_release
        release=self.schedule()
        self.make_due(release)
        self.page.refresh_from_db()
        self.page.builder_draft={}
        self.page.save(update_fields=["builder_draft"])
        self.assertFalse(execute_release(release.pk))
        release.refresh_from_db()
        self.assertEqual(release.status,"blocked")
        self.section.refresh_from_db()
        self.assertEqual(self.section.heading,"Original")

    def test_revoked_authority_blocks_release(self):
        from .management.commands.publish_due_pages import execute_release
        release=self.schedule()
        self.make_due(release)
        self.user.is_active=False
        self.user.save(update_fields=["is_active"])
        self.assertFalse(execute_release(release.pk))
        release.refresh_from_db()
        self.assertEqual(release.status,"blocked")

    def test_editor_can_submit_but_cannot_publish_or_schedule(self):
        from django.contrib.auth.models import Permission
        editor=get_user_model().objects.create_user(username="schedule-editor",password="test-password",is_staff=True)
        editor.user_permissions.add(*Permission.objects.filter(content_type__app_label="api",codename__in=["change_sitepage","change_pagesection","add_pagesection"]))
        self.client.force_login(editor)
        self.assertEqual(self.client.post(self.url,self.payload,format="json").status_code,403)
        self.assertEqual(self.client.post(self.url,dict(self.payload,action="publish"),format="json").status_code,403)
        self.assertEqual(self.client.post(self.url,dict(self.payload,action="submit_review"),format="json").status_code,200)


@override_settings(SECURE_SSL_REDIRECT=False)
class ElementEditorTests(APITestCase):
    def setUp(self):
        from .builder import snapshot, revision, draft_token
        self.page=SitePage.objects.create(slug="element-editor",name="Elements",use_cms_layout=True,seo_title="Keep SEO")
        self.section=PageSection.objects.create(page=self.page,heading="Original",button_label="Contact",button_url="/contact")
        self.user=get_user_model().objects.create_superuser(username="element-owner",password="test-password")
        self.client.force_login(self.user)
        self.url=f"/django-admin/studio/builder/{self.page.pk}/"
        self.rows=snapshot(self.page)
        self.design={"elements":{"button":{"desktop":{"width":220,"height":52,"radius":8,"background":"#173e29","hoverBackground":"#578344"},"mobile":{"width":150}},"heading":{"desktop":{"fontSize":40}}}}
        self.payload={"rows":self.rows,"revision":revision(self.rows,True),"draft_token":draft_token(self.page),"use_cms_layout":True}

    def test_element_styles_survive_draft_publish_and_revision(self):
        from .models import PageRevision
        from .serializers import PageSectionSerializer
        self.rows[0]["appearance"]=self.design
        response=self.client.post(self.url,dict(self.payload,action="save"),format="json")
        self.assertEqual(response.status_code,200,response.content)
        self.section.refresh_from_db()
        self.assertEqual(self.section.appearance,{})
        response=self.client.post(self.url,dict(self.payload,action="publish",draft_token=response.json()["draft_token"]),format="json")
        self.assertEqual(response.status_code,200,response.content)
        self.section.refresh_from_db()
        self.page.refresh_from_db()
        self.assertEqual(self.section.appearance,self.design)
        self.assertEqual(PageSectionSerializer(self.section).data["appearance"],self.design)
        self.assertEqual(self.section.button_url,"/contact")
        self.assertEqual(self.page.seo_title,"Keep SEO")
        self.assertEqual(PageRevision.objects.get(page=self.page,action="published").rows[0]["appearance"],self.design)

    def test_invalid_element_properties_rejected(self):
        for value in ({"button":{"desktop":{"background":"url(evil)"}}},{"button":{"desktop":{"width":True}}},{"button":{"mobile":{"height":9000}}},{"button":{"unknown":{"width":100}}},{"unknown":{"desktop":{"width":100}}}):
            self.rows[0]["appearance"]={"elements":value}
            self.assertEqual(self.client.post(self.url,dict(self.payload,action="save"),format="json").status_code,400)

    def test_scheduled_element_styles_are_preserved(self):
        from datetime import timedelta
        from django.utils import timezone
        from .management.commands.publish_due_pages import execute_release
        self.rows[0]["appearance"]=self.design
        response=self.client.post(self.url,dict(self.payload,action="schedule",due_at=(timezone.now()+timedelta(hours=1)).isoformat()),format="json")
        self.assertEqual(response.status_code,200,response.content)
        release=self.page.scheduled_releases.get()
        release.due_at=timezone.now()-timedelta(seconds=1)
        release.save(update_fields=["due_at"])
        self.assertTrue(execute_release(release.pk))
        self.section.refresh_from_db()
        self.assertEqual(self.section.appearance,self.design)


@override_settings(SECURE_SSL_REDIRECT=False)
class NestedLayoutTests(APITestCase):
    def setUp(self):
        from .builder import snapshot, revision, draft_token
        self.page=SitePage.objects.create(slug="nested-regression",name="Nested",use_cms_layout=True)
        self.section=PageSection.objects.create(page=self.page,heading="Legacy")
        self.user=get_user_model().objects.create_superuser(username="nested-owner",password="test-password")
        self.client.force_login(self.user)
        self.url=f"/django-admin/studio/builder/{self.page.pk}/"
        self.rows=snapshot(self.page)
        self.payload={"rows":self.rows,"revision":revision(self.rows,True),"draft_token":draft_token(self.page),"use_cms_layout":True}
        self.tree=[{"id":"root","kind":"container","text":"","url":"","styles":{"desktop":{"direction":"row"},"mobile":{"direction":"column"}},"children":[{"id":"cta","kind":"button","text":"Contact","url":"/contact","styles":{"desktop":{"width":220}},"children":[]}]}]

    def test_nested_tree_publish_preserves_legacy_content(self):
        from .serializers import PageSectionSerializer
        self.rows[0]["appearance"]={"tree":self.tree}
        saved=self.client.post(self.url,dict(self.payload,action="save"),format="json")
        self.assertEqual(saved.status_code,200,saved.content)
        self.section.refresh_from_db()
        self.assertEqual(self.section.appearance,{})
        response=self.client.post(self.url,dict(self.payload,action="publish",draft_token=saved.json()["draft_token"]),format="json")
        self.assertEqual(response.status_code,200,response.content)
        self.section.refresh_from_db()
        self.assertEqual(self.section.heading,"Legacy")
        self.assertEqual(PageSectionSerializer(self.section).data["appearance"]["tree"],self.tree)

    def test_invalid_tree_rejected(self):
        from .layout_tree import validate_tree
        for tree in ([self.tree[0],self.tree[0]],[dict(self.tree[0],children={})],[dict(self.tree[0],kind="button",url="javascript:alert(1)")]):
            with self.assertRaises(ValidationError):
                validate_tree(tree)
        self.rows[0]["appearance"]={"tree":[dict(self.tree[0],children={})]}
        self.assertEqual(self.client.post(self.url,dict(self.payload,action="save"),format="json").status_code,400)

    def test_template_json_roundtrip(self):
        import json
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .models import SectionTemplate
        rows=[dict(self.rows[0],id=None,appearance={"tree":self.tree})]
        content=json.dumps({"format":"ellfarm-template","version":1,"name":"Imported nested","rows":rows}).encode()
        url="/django-admin/studio/templates/"
        upload=SimpleUploadedFile("design.json",content,content_type="application/json")
        self.assertEqual(self.client.post(url,{"action":"import","template_file":upload},format="multipart").status_code,302)
        item=SectionTemplate.objects.get(name="Imported nested")
        self.assertEqual(self.client.get(url+"?export="+str(item.pk)).json()["rows"],rows)
        self.section.refresh_from_db()
        self.assertEqual(self.section.appearance,{})


@override_settings(SECURE_SSL_REDIRECT=False)
class StudioDesignLibraryTests(APITestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_superuser(username="design-library-owner",password="test-password")
        self.client.force_login(self.user)

    def test_design_packs_validate(self):
        from .global_components import PRESETS
        from .builder import validate_rows
        for name,rows in PRESETS.items():
            with self.subTest(name=name):
                self.assertTrue(validate_rows(rows,set(),{""}))
        self.assertContains(self.client.get("/django-admin/studio/templates/"),"Design gallery")

    def test_font_upload_rejects_invalid_and_unlicensed(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .models import StudioFont
        url="/django-admin/studio/fonts/"
        for licensed in ("yes","no"):
            response=self.client.post(url,{"family":"Invalid","weight":"400","licensed":licensed,"font":SimpleUploadedFile("bad.woff2",b"<html>bad</html>")},format="multipart")
            self.assertEqual(response.status_code,200)
        self.assertFalse(StudioFont.objects.exists())

    def test_font_upload_and_global_selection(self):
        from fontTools.fontBuilder import FontBuilder
        from fontTools.pens.ttGlyphPen import TTGlyphPen
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .models import StudioFont
        from .studio import DesignForm, DEFAULTS
        import io
        builder=FontBuilder(1000,isTTF=True)
        builder.setupGlyphOrder([".notdef","A"])
        builder.setupCharacterMap({65:"A"})
        glyph=TTGlyphPen(None).glyph()
        builder.setupGlyf({".notdef":glyph,"A":glyph})
        builder.setupHorizontalMetrics({".notdef":(500,0),"A":(500,0)})
        builder.setupHorizontalHeader(ascent=800,descent=-200)
        builder.setupNameTable({"familyName":"Test Face","styleName":"Regular","uniqueFontIdentifier":"Test Face Regular","fullName":"Test Face Regular","psName":"TestFace-Regular"})
        builder.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200)
        builder.setupPost()
        builder.font.flavor="woff2"
        buf=io.BytesIO()
        builder.font.save(buf)
        response=self.client.post("/django-admin/studio/fonts/",{"family":"Test Face","weight":"400","licensed":"yes","font":SimpleUploadedFile("test.woff2",buf.getvalue())},format="multipart")
        self.assertEqual(response.status_code,302,response.content[:500])
        item=StudioFont.objects.get()
        self.assertTrue(DesignForm(dict(DEFAULTS,heading_font=item.family)).is_valid())
        self.assertContains(self.client.get("/api/v1/fonts.css"),"Custom Test Face")
        response=self.client.get("/api/v1/fonts/"+item.digest+".woff2")
        self.assertEqual(response.content,buf.getvalue())
        self.assertEqual(response["Content-Type"],"font/woff2")

    def test_independent_images_must_be_registered(self):
        from .global_components import preset
        from .builder import validate_rows
        from django.core.exceptions import ValidationError
        row=preset("text","Pictures")
        row["appearance"]={"tree":[{"id":"one","kind":"image","image":"one.jpg"},{"id":"two","kind":"image","image":"two.jpg"}]}
        self.assertEqual(len(validate_rows([row],set(),{"","one.jpg","two.jpg"})[0]["appearance"]["tree"]),2)
        with self.assertRaises(ValidationError):
            validate_rows([row],set(),{"","one.jpg"})
