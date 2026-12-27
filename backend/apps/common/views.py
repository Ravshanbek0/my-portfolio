from django.conf import settings
from django.http import HttpResponse
from django.utils.cache import patch_cache_control
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe


@require_safe
@never_cache
def healthz(request):
    """Keep-alive uchun yengil javob: autentifikatsiyasiz, bazaga va tashqi xizmatlarga tegmaydi.

    `/api/v1/health/` bazani tekshiradi (monitoring uchun), bu esa faqat jarayon tirikligini bildiradi.
    """
    return HttpResponse("ok", content_type="text/plain")


class PublicCacheMixin:
    """Muvaffaqiyatli (200) ommaviy GET javoblariga `Cache-Control: public, max-age=...` qo'shadi."""

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        if request.method == "GET" and response.status_code == 200:
            patch_cache_control(response, public=True, max_age=settings.PUBLIC_CACHE_SECONDS)
        return response
