"""Production. Majburiy sozlama yo'q bo'lsa ilova ISHGA TUSHMAYDI (jimgina xavfsiz bo'lmagan holat yo'q)."""

from django.core.exceptions import ImproperlyConfigured

from config.env import env_bool, env_int, env_list, env_required, env_str, parse_database_url

from .base import *
from .base import BASE_DIR, derive_ip_hash_key

DEBUG = False

SECRET_KEY = env_required("SECRET_KEY")
if SECRET_KEY.startswith("dev-") or len(SECRET_KEY) < 50:
    raise ImproperlyConfigured("SECRET_KEY kamida 50 belgi va 'dev-' bilan boshlanmasligi kerak")
IP_HASH_KEY = env_str("IP_HASH_KEY") or derive_ip_hash_key(SECRET_KEY)

ADMIN_URL = env_required("ADMIN_URL").strip("/")
if ADMIN_URL.lower() in {"admin", "administrator", "login", "dashboard"}:
    raise ImproperlyConfigured("ADMIN_URL standart nom bo'lmasligi kerak (tasodifiy yo'l qo'ying)")

# Healthcheck ichkaridan (Host: 127.0.0.1) keladi, shu sababli localhost'lar qo'shilgan.
ALLOWED_HOSTS = [*env_list("ALLOWED_HOSTS"), "127.0.0.1", "localhost"]
if len(ALLOWED_HOSTS) == 2:
    raise ImproperlyConfigured("ALLOWED_HOSTS majburiy (masalan: api.example.com)")
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS")  # faqat frontend domeni(lari)

DATABASES = {"default": parse_database_url(env_required("DATABASE_URL"), BASE_DIR)}

# --- HTTPS va cookie'lar ------------------------------------------------------------------------

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # Caddy o'rnatadi
SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", True)
SECURE_REDIRECT_EXEMPT = [r"^api/v1/health/$"]  # Docker healthcheck http bilan keladi

SECURE_HSTS_SECONDS = env_int("SECURE_HSTS_SECONDS", 31536000)
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
# Preload qaytarib bo'lmaydigan majburiyat: faqat egasi ataylab yoqadi.
SECURE_HSTS_PRELOAD = env_bool("SECURE_HSTS_PRELOAD", False)
if not SECURE_HSTS_PRELOAD:
    SILENCED_SYSTEM_CHECKS = ["security.W021"]

SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Strict"
SESSION_COOKIE_AGE = 60 * 60 * 8  # admin sessiyasi 8 soat
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"

# --- Static (admin va Swagger UI) WhiteNoise orqali; media Caddy orqali ---------------------------

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}
