from django.db import transaction
from rest_framework import serializers
from .models import Article, Category, Enquiry, Event, EventRegistration, Farm, FarmVisitRequest, GalleryItem, Order, OrderItem, Product, SitePage, PageSection


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug", "description"]


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(source="category", queryset=Category.objects.all(), write_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "slug", "sku", "category", "category_id", "summary", "description", "pack_size", "price", "regular_price", "sale_price", "price_label", "availability", "image", "whatsapp_product_url", "is_featured"]


class FarmSerializer(serializers.ModelSerializer):
    class Meta:
        model = Farm
        fields = ["id", "name", "slug", "farm_type", "county", "sub_county", "ward", "address", "latitude", "longitude", "description", "learning_topics", "image"]


class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Article
        fields = ["id", "title", "slug", "category", "excerpt", "body", "cover_image", "published_at"]


class GalleryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = GalleryItem
        fields = ["id", "title", "category", "media_type", "image", "video_url", "alt_text"]


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = ["id", "title", "slug", "description", "venue", "starts_at", "ends_at", "registration_open"]


class OrderItemInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, max_value=10000)


class OrderCreateSerializer(serializers.ModelSerializer):
    items = OrderItemInputSerializer(many=True, max_length=100)

    class Meta:
        model = Order
        fields = ["id", "customer_name", "phone", "email", "delivery_location", "notes", "items", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_items(self, items):
        if not items:
            raise serializers.ValidationError("Add at least one product.")
        product_ids = [item["product_id"] for item in items]
        if len(set(product_ids)) != len(product_ids):
            raise serializers.ValidationError("Combine duplicate products into a single line.")
        active_ids = set(Product.objects.filter(id__in=product_ids, status=Product.Status.ACTIVE).exclude(availability=Product.Availability.OUT_OF_STOCK).values_list("id", flat=True))
        missing = set(product_ids) - active_ids
        if missing:
            raise serializers.ValidationError("One or more selected products are unavailable.")
        return items

    @transaction.atomic
    def create(self, validated_data):
        items = validated_data.pop("items")
        order = Order.objects.create(**validated_data)
        OrderItem.objects.bulk_create([
            OrderItem(order=order, product_id=item["product_id"], quantity=item["quantity"])
            for item in items
        ])
        return order


class CustomerSubmissionSerializer(serializers.ModelSerializer):
    message = serializers.CharField(max_length=4000, required=False, allow_blank=True)

    def validate(self, attrs):
        if not (attrs.get("phone") or attrs.get("email")):
            raise serializers.ValidationError("Provide a phone number or email address.")
        return attrs

    class Meta:
        fields = ["id", "name", "phone", "email", "location", "message", "created_at"]
        read_only_fields = ["id", "created_at"]


class EnquirySerializer(CustomerSubmissionSerializer):
    class Meta(CustomerSubmissionSerializer.Meta):
        model = Enquiry
        fields = CustomerSubmissionSerializer.Meta.fields + ["subject", "service"]


class FarmVisitSerializer(CustomerSubmissionSerializer):
    farm = serializers.PrimaryKeyRelatedField(queryset=Farm.objects.filter(status=Farm.Status.PUBLISHED))
    preferred_date = serializers.DateField(required=False, allow_null=True)

    class Meta(CustomerSubmissionSerializer.Meta):
        model = FarmVisitRequest
        fields = CustomerSubmissionSerializer.Meta.fields + ["farm", "preferred_date"]


class EventRegistrationSerializer(CustomerSubmissionSerializer):
    event = serializers.PrimaryKeyRelatedField(queryset=Event.objects.filter(status=Event.Status.PUBLISHED, registration_open=True))
    attendees = serializers.IntegerField(min_value=1, max_value=100)

    class Meta(CustomerSubmissionSerializer.Meta):
        model = EventRegistration
        fields = CustomerSubmissionSerializer.Meta.fields + ["event", "attendees"]



class PageSectionSerializer(serializers.ModelSerializer):
    appearance = serializers.SerializerMethodField()

    def get_appearance(self, obj):
        from .builder import appearance
        value=appearance(obj.appearance)
        if "tree" in value:
            from .builder import media_library
            media=media_library(obj.page)
            def resolve(items):
                return [{**item,**({"image_url":media.get(item.get("image"),{}).get("url","")} if item.get("image") else {}),"children":resolve(item.get("children",[]))} for item in items]
            value["tree"]=resolve(value["tree"])
        return value

    class Meta:
        model = PageSection
        fields = ["id", "section_type", "eyebrow", "heading", "body", "bullets", "image", "image_position", "button_label", "button_url", "background", "sort_order", "appearance"]


class SitePageSerializer(serializers.ModelSerializer):
    sections = serializers.SerializerMethodField()

    class Meta:
        model = SitePage
        fields = ["slug", "name", "hero_tag", "title", "description", "hero_image", "hero_style", "hero_alignment", "hero_height", "primary_button_label", "primary_button_url", "secondary_button_label", "secondary_button_url", "seo_title", "seo_description", "use_cms_layout", "updated_at", "sections"]

    def get_sections(self, obj):
        sections = obj.sections.filter(is_published=True).order_by("sort_order", "pk")
        return PageSectionSerializer(sections, many=True, context=self.context).data


from .models import WebsiteSettings

class WebsiteSettingsSerializer(serializers.ModelSerializer):
    design_tokens = serializers.SerializerMethodField()
    global_components = serializers.SerializerMethodField()

    def get_global_components(self, obj):
        from .global_components import public_components
        return public_components(obj.global_components)


    def get_design_tokens(self, obj):
        from .studio import design_values
        return design_values(obj) if obj.design_tokens else {}
    class Meta:
        model = WebsiteSettings
        fields = ["business_name","tagline","logo","dark_logo","favicon","social_image","whatsapp_number","secondary_phone","catalogue_url","whatsapp_message","whatsapp_contact","whatsapp_catalogue","floating_whatsapp","email","address","opening_hours","maps_url","facebook","instagram","tiktok","linkedin","youtube","primary_color","secondary_color","accent_color","background_color","seo_title","seo_description","footer_text","show_gallery_nav","show_events_nav","updated_at","design_tokens","global_components"]
        read_only_fields = fields
