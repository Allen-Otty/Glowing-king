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
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "pk")

    def __str__(self):
        return self.heading or f"{self.page.name} section"
