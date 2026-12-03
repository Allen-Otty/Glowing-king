from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny, IsAdminUser
from .models import Article, Category, Enquiry, Event, EventRegistration, Farm, FarmVisitRequest, GalleryItem, Order, Product
from .serializers import ArticleSerializer, CategorySerializer, EnquirySerializer, EventRegistrationSerializer, EventSerializer, FarmSerializer, FarmVisitSerializer, GalleryItemSerializer, OrderCreateSerializer, ProductSerializer


class PublicReadOnlyViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [AllowAny]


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
