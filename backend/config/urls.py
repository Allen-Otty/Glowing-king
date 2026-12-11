from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from django.http import JsonResponse, HttpResponseRedirect
from django.db import connection
from django.db.utils import DatabaseError
from rest_framework.routers import DefaultRouter
from api.security import StaffTokenView, StaffRefreshView
from api import views, studio, builder, global_components, studio_fonts

router = DefaultRouter()
router.register("categories", views.CategoryViewSet, basename="category")
router.register("products", views.ProductViewSet, basename="product")
router.register("farms", views.FarmViewSet, basename="farm")
router.register("articles", views.ArticleViewSet, basename="article")
router.register("gallery", views.GalleryItemViewSet, basename="gallery")
router.register("events", views.EventViewSet, basename="event")
router.register("pages", views.SitePageViewSet, basename="site-page")
router.register("orders", views.OrderViewSet, basename="order")
router.register("enquiries", views.EnquiryViewSet, basename="enquiry")
router.register("farm-visits", views.FarmVisitViewSet, basename="farm-visit")
router.register("event-registrations", views.EventRegistrationViewSet, basename="event-registration")

def health(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"})

def homepage(request):
    if settings.FRONTEND_URL:
        return HttpResponseRedirect(settings.FRONTEND_URL + "/")
    return JsonResponse({
        "service": "Elfarm Agro Ventures API",
        "admin": "/django-admin/",
        "api": "/api/v1/",
        "health": "/health/",
    })

urlpatterns = [
    path("", homepage, name="homepage"),
    path("health/", health),
    path("django-admin/studio/fonts/", admin.site.admin_view(studio_fonts.font_manager), name="ellfarm_fonts"),
    path("api/v1/fonts.css", studio_fonts.font_css, name="ellfarm_font_css"),
    path("api/v1/fonts/<str:digest>.woff2", studio_fonts.font_file, name="ellfarm_font_file"),
    path("django-admin/studio/globals/", admin.site.admin_view(global_components.globals_editor), name="ellfarm_globals"),
    path("django-admin/studio/templates/", admin.site.admin_view(global_components.templates_editor), name="ellfarm_templates"),
    path("django-admin/studio/builder/", admin.site.admin_view(builder.builder), name="ellfarm_builder"),
    path("django-admin/studio/builder/<int:page_id>/", admin.site.admin_view(builder.builder), name="ellfarm_builder_page"),
    path("django-admin/studio/", admin.site.admin_view(studio.studio), name="ellfarm_studio"),
    path("django-admin/", admin.site.urls),
    path("api/v1/design/", studio.public_design, name="public_design"),
    path("api/v1/website-settings/", views.website_settings, name="website_settings"),
    path("api/v1/website-media/", views.website_media, name="website_media"),
    path("api/v1/", include(router.urls)),
    path("api/v1/auth/token/", StaffTokenView.as_view(), name="token_obtain_pair"),
    path("api/v1/auth/token/refresh/", StaffRefreshView.as_view(), name="token_refresh"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
