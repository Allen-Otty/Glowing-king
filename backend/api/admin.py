import logging
from django.contrib import admin, messages
from django.http import HttpResponseRedirect
from cloudinary.exceptions import Error as CloudinaryError
from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings
from django.utils.html import format_html
from .media import ProductForm, FarmForm, ArticleForm, MediaForm, SitePageForm, PageSectionForm

admin.site.site_header = 'Elfarm Agro Ventures — Staff Console'
admin.site.site_title = 'Elfarm Staff'
admin.site.index_title = 'Farm and business management'
admin.site.site_url = settings.FRONTEND_URL + '/' if settings.FRONTEND_URL else '/'
from .models import Article, Category, Enquiry, Event, EventRegistration, Farm, FarmVisitRequest, GalleryItem, Order, OrderItem, Product, SitePage, PageSection

logger = logging.getLogger(__name__)

class MediaSaveAdminMixin:
    """Report failed remote media saves after Django rolls back its admin transaction."""
    def changeform_view(self, request, object_id=None, form_url='', extra_context=None):
        try:
            return super().changeform_view(request, object_id, form_url, extra_context)
        except (CloudinaryError, BotoCoreError, ClientError, OSError) as exc:
            if request.method != 'POST' or not request.FILES:
                raise
            # Never expose storage credentials or remote error payloads in admin messages.
            logger.error('CMS image save failed: model=%s error_type=%s', self.model._meta.label, type(exc).__name__)
            self.message_user(request, 'The image could not be saved to media storage. Your changes were not saved. Try saving text without the new image, or contact the administrator to check media storage.', level=messages.ERROR)
            return HttpResponseRedirect(request.path)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Product)
class ProductAdmin(MediaSaveAdminMixin, admin.ModelAdmin):
    form = ProductForm
    list_display = ("name", "sku", "category", "price", "regular_price", "sale_price", "availability", "status", "is_featured")
    list_editable = ("availability", "status", "is_featured")
    list_filter = ("status", "availability", "category", "is_featured")
    search_fields = ("name", "sku", "summary", "description")
    readonly_fields = ("created_at", "updated_at")
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        ("Product details", {"fields": ("name", "slug", "sku", "category", "summary", "description", "pack_size", "image")}),
        ("Pricing and availability", {"fields": ("price", "regular_price", "sale_price", "price_label", "availability")}),
        ("WhatsApp Business catalogue", {"fields": ("whatsapp_product_url",)}),
        ("Website publishing", {"fields": ("is_featured", "status")}),
        ("Record timestamps", {"fields": ("created_at", "updated_at")}),
    )

@admin.register(Farm)
class FarmAdmin(MediaSaveAdminMixin, admin.ModelAdmin):
    form = FarmForm
    list_display = ("name", "farm_type", "county", "status")
    list_filter = ("status", "farm_type", "county")
    search_fields = ("name", "county", "description")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Article)
class ArticleAdmin(MediaSaveAdminMixin, admin.ModelAdmin):
    form = ArticleForm
    list_display = ("title", "category", "status", "published_at")
    list_filter = ("status", "category")
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}

@admin.register(GalleryItem)
class GalleryItemAdmin(MediaSaveAdminMixin, admin.ModelAdmin):
    form = MediaForm
    list_display = ("thumbnail", "title", "category", "media_type", "is_published")
    search_fields = ("title", "category", "alt_text")
    readonly_fields = ("thumbnail", "created_at", "updated_at")
    ordering = ("-updated_at", "-pk")
    @admin.display(description="Preview")
    def thumbnail(self, obj):
        if obj.image:
            return format_html('<img src="{}" alt="" width="96" loading="lazy" style="height:64px;object-fit:cover;border-radius:4px">', obj.image.url)
        return "—"
    list_filter = ("category", "media_type", "is_published")

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "venue", "starts_at", "status", "registration_open")
    list_filter = ("status", "registration_open")
    prepopulated_fields = {"slug": ("title",)}

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "phone", "delivery_location", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("customer_name", "phone", "email")
    inlines = [OrderItemInline]
    readonly_fields = ("created_at", "updated_at")

@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "service", "status", "created_at")
    list_filter = ("status", "service", "created_at")
    search_fields = ("name", "phone", "email", "subject", "message")

@admin.register(FarmVisitRequest)
class FarmVisitAdmin(admin.ModelAdmin):
    list_display = ("name", "farm", "preferred_date", "status", "created_at")
    list_filter = ("status", "preferred_date")

@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ("name", "event", "attendees", "status", "created_at")
    list_filter = ("status", "event")



class PageSectionInline(admin.StackedInline):
    model = PageSection
    form = PageSectionForm
    extra = 0
    ordering = ("sort_order", "pk")
    fieldsets = (
        ("Section content", {"fields": ("sort_order", "section_type", "eyebrow", "heading", "body", "bullets", "image", "image_position")}),
        ("Call to action and appearance", {"fields": ("button_label", "button_url", "background", "is_published")}),
    )


@admin.register(SitePage)
class SitePageAdmin(MediaSaveAdminMixin, admin.ModelAdmin):
    form = SitePageForm
    list_display = ("name", "slug", "is_published", "use_cms_layout", "updated_at")
    list_filter = ("is_published", "use_cms_layout")
    search_fields = ("name", "slug", "title", "description", "seo_title")
    readonly_fields = ("created_at", "updated_at", "public_page_link", "public_api_link")
    inlines = [PageSectionInline]
    save_on_top = True

    @admin.display(description="Public website")
    def public_page_link(self, obj):
        if not obj or not obj.slug or not settings.FRONTEND_URL:
            return "Save the page first."
        return format_html('<a href="{}" target="_blank" rel="noopener">Open public page</a>', settings.FRONTEND_URL + ("/" if obj.slug == "home" else "/" + obj.slug))

    @admin.display(description="Published API data")
    def public_api_link(self, obj):
        return format_html('<a href="{}" target="_blank" rel="noopener">Inspect saved public content</a>', '/api/v1/pages/')

    fieldsets = (
        ("Page identity", {"fields": ("name", "slug", "is_published", "use_cms_layout", "public_page_link", "public_api_link")}),
        ("Page heading and image", {"fields": ("hero_tag", "title", "description", "hero_image")}),
        ("Homepage hero design", {"fields": ("hero_style", "hero_alignment", "hero_height")}),
        ("Hero buttons", {"fields": ("primary_button_label", "primary_button_url", "secondary_button_label", "secondary_button_url")}),
        ("Search engine preview", {"fields": ("seo_title", "seo_description")}),
        ("Record timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(PageSection)
class PageSectionAdmin(MediaSaveAdminMixin, admin.ModelAdmin):
    form = PageSectionForm
    list_display = ("heading", "page", "section_type", "sort_order", "is_published")
    list_filter = ("page", "section_type", "background", "is_published")
    search_fields = ("heading", "eyebrow", "body", "page__name")
    ordering = ("page__name", "sort_order")


from .models import WebsiteSettings
from .media import WebsiteSettingsForm

@admin.register(WebsiteSettings)
class WebsiteSettingsAdmin(MediaSaveAdminMixin, admin.ModelAdmin):
    form = WebsiteSettingsForm
    list_display = ("business_name", "whatsapp_number", "updated_at")
    readonly_fields = ("updated_at",)
    save_on_top = True
    fieldsets = (
        ("Brand identity", {"fields": ("business_name", "tagline", "logo", "dark_logo", "favicon")}),
        ("WhatsApp Business", {"fields": ("whatsapp_number", "catalogue_url", "whatsapp_message", "whatsapp_contact", "whatsapp_catalogue", "floating_whatsapp")}),
        ("Contact and location", {"fields": ("secondary_phone", "email", "address", "maps_url", "opening_hours")}),
        ("Social media", {"fields": ("facebook", "instagram", "tiktok", "linkedin", "youtube")}),
        ("Brand colours", {"fields": ("primary_color", "secondary_color", "accent_color", "background_color")}),
        ("Search and sharing", {"fields": ("seo_title", "seo_description", "social_image")}),
        ("Website preferences", {"fields": ("footer_text", "show_gallery_nav", "show_events_nav", "updated_at")}),
    )

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not WebsiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
