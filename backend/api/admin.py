from django.contrib import admin

admin.site.site_header = 'Elfarm Agro Ventures — Staff Console'
admin.site.site_title = 'Elfarm Staff'
admin.site.index_title = 'Farm and business management'
from .models import Article, Category, Enquiry, Event, EventRegistration, Farm, FarmVisitRequest, GalleryItem, Order, OrderItem, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "status", "is_featured")
    list_filter = ("status", "category", "is_featured")
    search_fields = ("name", "summary", "description")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Farm)
class FarmAdmin(admin.ModelAdmin):
    list_display = ("name", "farm_type", "county", "status")
    list_filter = ("status", "farm_type", "county")
    search_fields = ("name", "county", "description")
    prepopulated_fields = {"slug": ("name",)}

@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "status", "published_at")
    list_filter = ("status", "category")
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}

@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "media_type", "is_published")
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
