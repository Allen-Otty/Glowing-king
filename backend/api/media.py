"""Staff-managed public website photography. No schema changes required."""
from io import BytesIO
from uuid import uuid4
from PIL import Image, ImageOps, UnidentifiedImageError
from django import forms
from django.core.files.uploadedfile import SimpleUploadedFile, UploadedFile
from django.core.exceptions import ValidationError
from .models import GalleryItem, Product, Farm, Article, SitePage, PageSection

SLOTS = {
    "home:hero": "Homepage hero",
    "home:hero-slide-2": "Homepage slideshow — photo 2",
    "home:hero-slide-3": "Homepage slideshow — photo 3",
    "home:hero-slide-4": "Homepage slideshow — photo 4",
    "farm:piggery": "Piggery",
    "farm:indigenous-poultry": "Indigenous poultry",
    "farm:dairy-goats": "Dairy goats",
    "farm:rabbits": "Rabbits",
    "farm:horticulture": "Horticulture",
    "service:livestock": "Livestock service",
    "service:horticulture": "Horticulture service",
    "service:animal-feeds": "Agricultural inputs service",
    "service:extension": "Extension and farmer education",
    "service:veterinary-support": "Veterinary support",
    "service:farm-management": "Farm planning and management",
    "product:1": "Animal feeds",
    "product:2": "Seeds",
    "product:3": "Fruit trees and seedlings",
    "product:4": "Pigs",
    "product:5": "Indigenous poultry",
    "product:6": "Dairy goats",
    "product:7": "Rabbits",
    "product:8": "African leafy vegetables",
    "product:9": "Fertilizers",
}

def normalize_photo(upload):
    if not isinstance(upload, UploadedFile):
        return upload
    if upload.size > 12 * 1024 * 1024:
        raise ValidationError("Choose an image no larger than 12 MB.")
    try:
        upload.seek(0)
        with Image.open(upload) as original:
            if original.format not in {"JPEG", "PNG", "WEBP"} or getattr(original, "is_animated", False):
                raise ValidationError("Choose a still JPEG, PNG or WebP image.")
            if original.width * original.height > 25_000_000:
                raise ValidationError("Image exceeds 25 megapixels.")
            image = ImageOps.exif_transpose(original)
            image.thumbnail((1920, 1920), Image.Resampling.LANCZOS)
            if image.mode in ("RGBA", "LA") or "transparency" in image.info:
                rgba = image.convert("RGBA")
                background = Image.new("RGB", rgba.size, "white")
                background.paste(rgba, mask=rgba.getchannel("A"))
                image = background
            else:
                image = image.convert("RGB")
            output = BytesIO()
            image.save(output, "WEBP", quality=82, method=4)
        return SimpleUploadedFile(uuid4().hex + ".webp", output.getvalue(), content_type="image/webp")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise ValidationError("Invalid or unsafe image.") from exc

class PhotoForm(forms.ModelForm):
    photo_field = "image"
    def clean(self):
        cleaned = super().clean()
        value = cleaned.get(self.photo_field)
        if isinstance(value, UploadedFile):
            try:
                cleaned[self.photo_field] = normalize_photo(value)
            except ValidationError as exc:
                self.add_error(self.photo_field, exc)
        return cleaned

class ProductForm(PhotoForm):
    class Meta:
        model = Product
        fields = "__all__"
    def clean_price(self):
        price = self.cleaned_data["price"]
        if price is not None and price < 0:
            raise ValidationError("Price cannot be negative.")
        return price

class FarmForm(PhotoForm):
    class Meta:
        model = Farm
        fields = "__all__"

class ArticleForm(PhotoForm):
    photo_field = "cover_image"
    class Meta:
        model = Article
        fields = "__all__"

class MediaForm(PhotoForm):
    website_slot = forms.ChoiceField(choices=[("", "Gallery only"), *SLOTS.items()], required=False,
        help_text="Choose where to show this photo on the public website. The newest published image for a slot is used.")

    class Meta:
        model = GalleryItem
        fields = "__all__"
        help_texts = {"category": "Gallery category; website slot selection overrides this value.",
                      "image": "Public business photographs only. JPEG, PNG or WebP, up to 12 MB / 25 MP. Automatically resized and stripped of metadata."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.category in SLOTS:
            self.fields["website_slot"].initial = self.instance.category

    def clean(self):
        cleaned = super().clean()
        slot = cleaned.get("website_slot")
        category = cleaned.get("category", "")
        if slot:
            cleaned["category"] = slot
        elif category in SLOTS:
            cleaned["category"] = ""
        elif ":" in category:
            self.add_error("category", "Use the website slot dropdown for reserved categories.")
        if slot and cleaned.get("media_type") != GalleryItem.MediaType.IMAGE:
            self.add_error("media_type", "Website slots require a photograph.")
        if cleaned.get("is_published") and cleaned.get("media_type") == GalleryItem.MediaType.IMAGE:
            if not cleaned.get("image"):
                self.add_error("image", "Upload a photo before publishing.")
            if not cleaned.get("alt_text", "").strip():
                self.add_error("alt_text", "Describe the photo for accessibility.")
        return cleaned



class SitePageForm(PhotoForm):
    photo_field = "hero_image"

    class Meta:
        model = SitePage
        fields = "__all__"


class PageSectionForm(PhotoForm):
    photo_field = "image"

    class Meta:
        model = PageSection
        fields = "__all__"


from .models import WebsiteSettings

class WebsiteSettingsForm(forms.ModelForm):
    class Meta:
        model = WebsiteSettings
        fields = "__all__"

    def clean(self):
        cleaned = super().clean()
        for field in ("logo", "dark_logo", "favicon", "social_image"):
            upload = cleaned.get(field)
            if not isinstance(upload, UploadedFile):
                continue
            try:
                if upload.size > 12 * 1024 * 1024:
                    raise ValidationError("Choose an image no larger than 12 MB.")
                upload.seek(0)
                with Image.open(upload) as original:
                    if original.format not in {"PNG", "JPEG", "WEBP"} or getattr(original, "is_animated", False) or original.width * original.height > 25_000_000:
                        raise ValidationError("Choose a still PNG, JPEG or WebP image, up to 25 megapixels.")
                    image = ImageOps.exif_transpose(original).convert("RGBA")
                    limit = 128 if field == "favicon" else 1600 if field == "social_image" else 800
                    image.thumbnail((limit, limit), Image.Resampling.LANCZOS)
                    output = BytesIO()
                    image.save(output, "WEBP", lossless=True, method=4)
                cleaned[field] = SimpleUploadedFile(uuid4().hex + ".webp", output.getvalue(), content_type="image/webp")
            except (ValidationError, UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
                self.add_error(field, exc if isinstance(exc, ValidationError) else "Invalid or unsafe image.")
        return cleaned
