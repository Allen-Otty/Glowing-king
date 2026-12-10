from rest_framework import mixins, viewsets
from rest_framework.throttling import AnonRateThrottle
from django.utils.cache import add_never_cache_headers
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.response import Response
from .media import SLOTS
from rest_framework.permissions import AllowAny, IsAdminUser
from .models import Article, Category, Enquiry, Event, EventRegistration, Farm, FarmVisitRequest, GalleryItem, Order, Product, SitePage
from .serializers import ArticleSerializer, CategorySerializer, EnquirySerializer, EventRegistrationSerializer, EventSerializer, FarmSerializer, FarmVisitSerializer, GalleryItemSerializer, OrderCreateSerializer, ProductSerializer, SitePageSerializer


class PublicContentThrottle(AnonRateThrottle):
    scope = 'public_content'


class PublicReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]
    throttle_classes = [PublicContentThrottle]

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        add_never_cache_headers(response)
        return response


class CategoryViewSet(PublicReadOnlyViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer


class ProductViewSet(PublicReadOnlyViewSet):
    queryset = Product.objects.filter(status=Product.Status.ACTIVE, category__isnull=False).select_related("category").order_by("-is_featured", "name")
    serializer_class = ProductSerializer


class FarmViewSet(PublicReadOnlyViewSet):
    queryset = Farm.objects.filter(status=Farm.Status.PUBLISHED).order_by("name")
    serializer_class = FarmSerializer


class ArticleViewSet(PublicReadOnlyViewSet):
    queryset = Article.objects.filter(status=Article.Status.PUBLISHED).order_by("-published_at", "-created_at")
    serializer_class = ArticleSerializer


class GalleryItemViewSet(PublicReadOnlyViewSet):
    queryset = GalleryItem.objects.filter(is_published=True).order_by("-created_at")
    serializer_class = GalleryItemSerializer


class EventViewSet(PublicReadOnlyViewSet):
    queryset = Event.objects.filter(status=Event.Status.PUBLISHED).order_by("starts_at")
    serializer_class = EventSerializer


class PublicCreateViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    permission_classes = [AllowAny]


class OrderViewSet(PublicCreateViewSet):
    serializer_class = OrderCreateSerializer
    queryset = Order.objects.none()


class EnquiryViewSet(PublicCreateViewSet):
    serializer_class = EnquirySerializer
    queryset = Enquiry.objects.none()


class FarmVisitViewSet(PublicCreateViewSet):
    serializer_class = FarmVisitSerializer
    queryset = FarmVisitRequest.objects.none()


class EventRegistrationViewSet(PublicCreateViewSet):
    serializer_class = EventRegistrationSerializer
    queryset = EventRegistration.objects.none()

@api_view(["GET"])
@permission_classes([AllowAny])
@throttle_classes([PublicContentThrottle])
def website_media(request):
    """Only published, selected website photographs. Do not expose draft records."""
    photos = GalleryItem.objects.filter(is_published=True, media_type=GalleryItem.MediaType.IMAGE,
        category__in=SLOTS).exclude(image="").order_by("-updated_at", "-pk")
    result = {}
    for item in photos.iterator():
        if item.category not in result:
            result[item.category] = {"url": request.build_absolute_uri(item.image.url),
                                     "alt": item.alt_text or item.title}
        if len(result) == len(SLOTS):
            break
    response = Response(result)
    add_never_cache_headers(response)
    return response



class SitePageViewSet(PublicReadOnlyViewSet):
    queryset = SitePage.objects.filter(is_published=True).prefetch_related("sections").order_by("name")
    serializer_class = SitePageSerializer


from .models import WebsiteSettings
from .serializers import WebsiteSettingsSerializer

@api_view(["GET"])
@permission_classes([AllowAny])
@throttle_classes([PublicContentThrottle])
def website_settings(request):
    record = WebsiteSettings.objects.filter(pk=1).first() or WebsiteSettings()
    response = Response(WebsiteSettingsSerializer(record, context={"request": request}).data)
    add_never_cache_headers(response)
    return response
