"""URL'lar. Standart `/admin/` YO'Q: admin yo'li ADMIN_URL env'dan olinadi."""

from csp.constants import SELF
from csp.decorators import csp_update
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerSplitView

from apps.common.views import healthz

# Swagger UI uchun faqat shu sahifada: inline uslub va data: rasmlar. Skript esa alohida URL'dan
# (SplitView) keladi, shuning uchun `script-src` qattiq 'self' bo'lib qoladi.
swagger_view = csp_update({"style-src": [SELF, "'unsafe-inline'"], "img-src": [SELF, "data:"]})(
    SpectacularSwaggerSplitView.as_view(url_name="schema")
)

urlpatterns = [
    path("healthz", healthz, name="healthz"),
    path(f"{settings.ADMIN_URL}/", admin.site.urls),
    path("api/v1/", include("apps.portfolio.urls")),
    path("api/v1/", include("apps.contact.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", swagger_view, name="swagger-ui"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
