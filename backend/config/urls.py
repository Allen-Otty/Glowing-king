from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from api.security import StaffTokenView, StaffRefreshView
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
    path("api/v1/website-media/", views.website_media, name="website_media"),
    path("api/v1/", include(router.urls)),
    path("api/v1/auth/token/", StaffTokenView.as_view(), name="token_obtain_pair"),
    path("api/v1/auth/token/refresh/", StaffRefreshView.as_view(), name="token_refresh"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
