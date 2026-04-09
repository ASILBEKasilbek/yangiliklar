from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView


TokenObtainPairView = extend_schema(
    tags=["Auth"],
    summary="JWT token olish",
    description=(
        "Username va password bilan **access** + **refresh** token oling.\n\n"
        "Olingan `access` tokenni Swagger **Authorize** maydoniga `<token>` ko'rinishida kiriting."
    ),
)(TokenObtainPairView)

TokenRefreshView = extend_schema(
    tags=["Auth"],
    summary="JWT token yangilash",
    description="Muddati o'tgan access tokenni refresh token orqali yangilang.",
)(TokenRefreshView)


urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    path("", include("news.urls", namespace="news")),

    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    path("swagger/", RedirectView.as_view(url="/api/docs/", permanent=False), name="swagger-redirect"),
    path("", RedirectView.as_view(url="/api/docs/", permanent=False), name="home"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
