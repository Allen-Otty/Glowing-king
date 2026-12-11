from django.db import models
from django.core.exceptions import ValidationError
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Category(TimeStampedModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    description = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        ARCHIVED = "archived", "Archived"

    class Availability(models.TextChoices):
        IN_STOCK = "in_stock", "In stock"
        ON_REQUEST = "on_request", "Availability on request"
        OUT_OF_STOCK = "out_of_stock", "Out of stock"

    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    sku = models.CharField(max_length=64, unique=True, null=True, blank=True,
        help_text="Optional unique stock keeping unit for internal product tracking.")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    summary = models.CharField(max_length=280, blank=True)
    description = models.TextField(blank=True)
    pack_size = models.CharField(max_length=100, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
        help_text="Legacy/current public price. Regular and discounted prices below take display priority when provided.")
    regular_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    sale_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
        help_text="Optional discounted price. Enter a regular price as well.")
    price_label = models.CharField(max_length=80, blank=True, help_text="Use 'Request a quote' where no fixed price is published.")
    availability = models.CharField(max_length=16, choices=Availability.choices, default=Availability.ON_REQUEST)
    image = models.ImageField(upload_to="products/", blank=True,
        help_text="Public product photograph. Stored using the configured Cloudinary media storage.")
    whatsapp_product_url = models.URLField(max_length=500, blank=True,
        help_text="Optional HTTPS product-share link copied from the Elfarm WhatsApp Business catalogue.")
    is_featured = models.BooleanField(default=False)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)

    def clean(self):
        super().clean()
        errors = {}
        for field in ("price", "regular_price", "sale_price"):
            amount = getattr(self, field)
            if amount is not None and amount < 0:
                errors[field] = "Price cannot be negative."
        if self.sale_price is not None:
            if self.regular_price is None:
                errors["regular_price"] = "Enter a regular price when a discounted price is set."
            elif self.sale_price > self.regular_price:
                errors["sale_price"] = "Discounted price cannot exceed the regular price."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Farm(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    farm_type = models.CharField(max_length=100, blank=True)
    county = models.CharField(max_length=100, blank=True)
    sub_county = models.CharField(max_length=100, blank=True)
    ward = models.CharField(max_length=100, blank=True)
    address = models.CharField(max_length=255, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    description = models.TextField(blank=True)
    learning_topics = models.JSONField(default=list, blank=True)
    image = models.ImageField(upload_to="farms/", blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Article(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"

    title = models.CharField(max_length=220)
    slug = models.SlugField(max_length=240, unique=True, blank=True)
    category = models.CharField(max_length=100, blank=True)
    excerpt = models.CharField(max_length=320, blank=True)
    body = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to="articles/", blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    published_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class GalleryItem(TimeStampedModel):
    class MediaType(models.TextChoices):
        IMAGE = "image", "Image"
        VIDEO = "video", "Video"

    title = models.CharField(max_length=180)
    category = models.CharField(max_length=100, blank=True)
    media_type = models.CharField(max_length=10, choices=MediaType.choices, default=MediaType.IMAGE)
    image = models.ImageField(upload_to="gallery/", blank=True)
    video_url = models.URLField(blank=True)
    alt_text = models.CharField(max_length=240, blank=True)
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class Event(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PUBLISHED = "published", "Published"
        CANCELLED = "cancelled", "Cancelled"

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField(blank=True)
    venue = models.CharField(max_length=180, blank=True)
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    registration_open = models.BooleanField(default=False)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class CustomerSubmission(TimeStampedModel):
    class Status(models.TextChoices):
        NEW = "new", "New"
        IN_PROGRESS = "in_progress", "In progress"
        CLOSED = "closed", "Closed"

    name = models.CharField(max_length=160)
    phone = models.CharField(max_length=32, blank=True)
    email = models.EmailField(blank=True)
    location = models.CharField(max_length=180, blank=True)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)


class Order(TimeStampedModel):
    class Status(models.TextChoices):
        NEW = "new", "New"
        CONFIRMED = "confirmed", "Confirmed"
        PROCESSING = "processing", "Processing"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    customer_name = models.CharField(max_length=160)
    phone = models.CharField(max_length=32)
    email = models.EmailField(blank=True)
    delivery_location = models.CharField(max_length=180)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)

    def __str__(self):
        return f"Order #{self.pk} — {self.customer_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(quantity__gte=1), name="order_item_quantity_gte_1")]


class Enquiry(CustomerSubmission):
    subject = models.CharField(max_length=180, blank=True)
    service = models.CharField(max_length=100, blank=True)


class FarmVisitRequest(CustomerSubmission):
    farm = models.ForeignKey(Farm, on_delete=models.PROTECT, related_name="visit_requests")
    preferred_date = models.DateField(null=True, blank=True)


class EventRegistration(CustomerSubmission):
    event = models.ForeignKey(Event, on_delete=models.PROTECT, related_name="registrations")
    attendees = models.PositiveIntegerField(default=1)



class SitePage(TimeStampedModel):
    """Editable copy and section layout for a public website route."""
    slug = models.SlugField(max_length=100, unique=True, help_text="Route key, e.g. home, about, services, farms, shop, knowledge, contact, gallery or events.")
    name = models.CharField(max_length=120, help_text="Internal page name shown in the staff CMS.")
    hero_tag = models.CharField(max_length=120, blank=True)
    title = models.CharField(max_length=240, blank=True)
    description = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to="pages/", blank=True)
    hero_style = models.CharField(max_length=12, choices=[("static", "Static photograph"), ("parallax", "Parallax scroll"), ("panorama", "Horizontal panorama"), ("slideshow", "Image slideshow")], default="static", help_text="Homepage hero effect. Add slideshow photos in Gallery items using Homepage slide slots.")
    hero_alignment = models.CharField(max_length=8, choices=[("left", "Left"), ("center", "Centered"), ("right", "Right")], default="left", help_text="Homepage hero text alignment.")
    hero_height = models.CharField(max_length=8, choices=[("standard", "Standard"), ("compact", "Compact"), ("full", "Full viewport")], default="standard", help_text="Homepage hero height.")
    primary_button_label = models.CharField(max_length=80, blank=True)
    primary_button_url = models.CharField(max_length=500, blank=True)
    secondary_button_label = models.CharField(max_length=80, blank=True)
    secondary_button_url = models.CharField(max_length=500, blank=True)
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=160, blank=True)
    builder_draft = models.JSONField(default=dict, blank=True, editable=False)
    use_cms_layout = models.BooleanField(default=False, help_text="When enabled and at least one section is published, the CMS sections replace the page's built-in body layout.")
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class PageSection(TimeStampedModel):
    class SectionType(models.TextChoices):
        TEXT = "text", "Text section"
        IMAGE_TEXT = "image_text", "Image and text"
        FEATURE_LIST = "feature_list", "Feature list"
        CALLOUT = "callout", "Callout"
        CTA = "cta", "Call to action"
        CARDS = "cards", "Card grid"
        ACCORDION = "accordion", "Expandable information"
        CENTERED = "centered", "Centered editorial section"

    class Background(models.TextChoices):
        WHITE = "white", "White"
        LIGHT = "light", "Light"
        DARK = "dark", "Dark green"

    class ImagePosition(models.TextChoices):
        LEFT = "left", "Image left"
        RIGHT = "right", "Image right"

    page = models.ForeignKey(SitePage, on_delete=models.CASCADE, related_name="sections")
    section_type = models.CharField(max_length=16, choices=SectionType.choices, default=SectionType.TEXT)
    eyebrow = models.CharField(max_length=120, blank=True)
    heading = models.CharField(max_length=240, blank=True)
    body = models.TextField(blank=True, help_text="Plain text. Separate paragraphs with a blank line.")
    bullets = models.TextField(blank=True, help_text="Optional list: enter one item per line. For cards and accordion, use Title | Description.")
    image = models.ImageField(upload_to="page-sections/", blank=True)
    image_position = models.CharField(max_length=8, choices=ImagePosition.choices, default=ImagePosition.LEFT)
    button_label = models.CharField(max_length=80, blank=True)
    button_url = models.CharField(max_length=500, blank=True, help_text="Use a site path such as /contact or a full HTTPS URL.")
    background = models.CharField(max_length=8, choices=Background.choices, default=Background.WHITE)
    appearance = models.JSONField(default=dict, blank=True, editable=False)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "pk")

    def __str__(self):
        return self.heading or f"{self.page.name} section"


class WebsiteSettings(TimeStampedModel):
    """Singleton public configuration. Never stores credentials."""
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    business_name = models.CharField(max_length=120, default="Ellfarm Agri-Ventures")
    tagline = models.CharField(max_length=180, default="Farm · Innovation · Sustainability", blank=True)
    logo = models.ImageField(upload_to="branding/", blank=True)
    dark_logo = models.ImageField(upload_to="branding/", blank=True)
    favicon = models.ImageField(upload_to="branding/", blank=True)
    social_image = models.ImageField(upload_to="branding/", blank=True)
    whatsapp_number = models.CharField(max_length=24, default="254719728383", help_text="International number, e.g. +254719728383.")
    secondary_phone = models.CharField(max_length=40, blank=True)
    catalogue_url = models.URLField(max_length=500, blank=True, help_text="Leave blank to derive the catalogue link from your WhatsApp number.")
    whatsapp_message = models.CharField(max_length=500, default="Hello Ellfarm Agri-Ventures, I would like to make an enquiry.")
    whatsapp_contact = models.BooleanField(default=True)
    whatsapp_catalogue = models.BooleanField(default=True)
    floating_whatsapp = models.BooleanField(default=True)
    email = models.EmailField(default="elfarmagroventures@gmail.com", blank=True)
    address = models.CharField(max_length=250, default="Mwibona Ward, Luanda Township, Vihiga County, Kenya")
    opening_hours = models.CharField(max_length=250, blank=True)
    maps_url = models.URLField(max_length=500, blank=True)
    facebook = models.URLField(max_length=500, blank=True)
    instagram = models.URLField(max_length=500, blank=True)
    tiktok = models.URLField(max_length=500, blank=True)
    linkedin = models.URLField(max_length=500, blank=True)
    youtube = models.URLField(max_length=500, blank=True)
    primary_color = models.CharField(max_length=7, default="#173e29")
    secondary_color = models.CharField(max_length=7, default="#578344")
    accent_color = models.CharField(max_length=7, default="#dfc478")
    background_color = models.CharField(max_length=7, default="#f3f2e9")
    seo_title = models.CharField(max_length=70, default="Ellfarm Agri-Ventures | Integrated Agriculture Kenya", blank=True)
    seo_description = models.CharField(max_length=160, default="Integrated agriculture, consultancy and practical farmer education in Vihiga County, Kenya.", blank=True)
    footer_text = models.CharField(max_length=250, default="Growing with farmers.", blank=True)
    show_gallery_nav = models.BooleanField(default=False)
    show_events_nav = models.BooleanField(default=False)
    design_tokens = models.JSONField(default=dict, blank=True, editable=False)
    global_components = models.JSONField(default=dict, blank=True, editable=False)

    class Meta:
        verbose_name = "Website settings"
        verbose_name_plural = "Website settings"
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name="website_settings_singleton")]

    def __str__(self):
        return self.business_name

    def clean(self):
        import re
        from urllib.parse import urlsplit
        super().clean()
        errors = {}
        raw = self.whatsapp_number.strip()
        digits = re.sub(r"[^0-9]", "", raw)
        if not re.fullmatch(r"\+?[0-9\s()-]+", raw) or not re.fullmatch(r"[1-9][0-9]{7,14}", digits):
            errors["whatsapp_number"] = "Enter an international number including the country code."
        else:
            self.whatsapp_number = digits
        for field in ("primary_color", "secondary_color", "accent_color", "background_color"):
            if not re.fullmatch(r"#[0-9a-fA-F]{6}", getattr(self, field)):
                errors[field] = "Enter a six-digit hex colour, e.g. #173e29."
        for field in ("catalogue_url", "maps_url", "facebook", "instagram", "tiktok", "linkedin", "youtube"):
            value = getattr(self, field)
            if not value:
                continue
            try:
                parsed = urlsplit(value)
                valid = parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password and parsed.port in (None, 443)
                if field == "catalogue_url":
                    valid = valid and parsed.hostname == "wa.me" and parsed.path.rstrip("/") == "/c/" + digits and not parsed.query and not parsed.fragment
            except ValueError:
                valid = False
            if not valid:
                errors[field] = "Use https://wa.me/c/ followed by your configured WhatsApp number." if field == "catalogue_url" else "Enter a secure HTTPS link without credentials."
        if errors:
            raise ValidationError(errors)


class SectionTemplate(models.Model):
    name = models.CharField(max_length=120, unique=True)
    rows = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class PageRevision(models.Model):
    page = models.ForeignKey(SitePage, on_delete=models.CASCADE, related_name="studio_revisions")
    rows = models.JSONField(default=list)
    use_cms_layout = models.BooleanField(default=False)
    actor = models.CharField(max_length=150)
    action = models.CharField(max_length=24)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-pk"]
        permissions = [("publish_studio_page", "Can publish Studio page sections")]


class ScheduledPageRelease(models.Model):
    page = models.ForeignKey(SitePage, on_delete=models.CASCADE, related_name="scheduled_releases")
    rows = models.JSONField(default=list)
    use_cms_layout = models.BooleanField(default=False)
    base_revision = models.CharField(max_length=64)
    draft_revision = models.CharField(max_length=64)
    actor = models.ForeignKey("auth.User", on_delete=models.SET_NULL, null=True)
    due_at = models.DateTimeField(db_index=True)
    status = models.CharField(max_length=16, default="pending")
    error = models.CharField(max_length=250, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class StudioFont(models.Model):
    family = models.CharField(max_length=64, unique=True)
    digest = models.CharField(max_length=64, unique=True)
    data = models.BinaryField(editable=False)
    weight = models.PositiveSmallIntegerField(default=400)
    created_at = models.DateTimeField(auto_now_add=True)
