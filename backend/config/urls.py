from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from api import views

router = DefaultRouter()
router.register("categories", views.CategoryViewSet, basename="category")
router.register("products", views.ProductViewSet, basename="product")
router.register("farms", views.FarmViewSet, basename="farm")
router.register("articles", views.ArticleViewSet, basename="article")
router.register("gallery", views.GalleryItemViewSet, basename="gallery")
router.register("events", views.EventViewSet, basename="event")
router.register("orders", views.OrderViewSet, basename="order")
router.register("enquiries", views.EnquiryViewSet, basename="enquiry")
router.register("farm-visits", views.FarmVisitViewSet, basename="farm-visit")
router.register("event-registrations", views.EventRegistrationViewSet, basename="event-registration")

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("api/v1/", include(router.urls)),
    path("api/v1/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/v1/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
