"""Barcha muhitlar uchun umumiy sozlamalar. Sirlar va muhitga xos qiymatlar dev/prod/test faylida."""

from __future__ import annotations

import hashlib
from datetime import timedelta
from pathlib import Path

from csp.constants import NONE, SELF

from config.env import env_int, env_list, env_str

BASE_DIR = Path(__file__).resolve().parents[2]

# --- Ilovalar -----------------------------------------------------------------------------------

INSTALLED_APPS = [
    # `django.contrib.admin` o'rniga: OTP (2FA) talab qiladigan admin sayt
    "apps.common.admin_config.PortfolioAdminConfig",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # uchinchi tomon
    "rest_framework",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    "corsheaders",
    "csp",
    "axes",
    "django_otp",
    "django_otp.plugins.otp_totp",
    "django_otp.plugins.otp_static",
    # o'zimizniki
    "apps.common",
    "apps.portfolio",
    "apps.contact",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "csp.middleware.CSPMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django_otp.middleware.OTPMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "axes.middleware.AxesMiddleware",  # doim oxirida
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Til va vaqt --------------------------------------------------------------------------------

# Admin ingliz tilida (sayt kontenti uz/en maydonlarda saqlanadi, bu Django tilidan mustaqil).
LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Tashkent"
USE_I18N = False
USE_TZ = True

# --- Autentifikatsiya (faqat admin) -------------------------------------------------------------

AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",  # birinchi: bloklangan IP'ni o'tkazmaydi
    "django.contrib.auth.backends.ModelBackend",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Login urinishlarini cheklash (django-axes): 5 ta xato -> 1 soat blok, IP bo'yicha.
AXES_FAILURE_LIMIT = env_int("AXES_FAILURE_LIMIT", 5)
AXES_COOLOFF_TIME = timedelta(minutes=env_int("AXES_COOLOFF_MINUTES", 60))
AXES_LOCKOUT_PARAMETERS = ["ip_address"]
AXES_RESET_ON_SUCCESS = True
# IP'ni throttle va hash bilan bir xil usulda aniqlaymiz (proxy ortida ham to'g'ri).
AXES_CLIENT_IP_CALLABLE = "apps.common.ip.get_client_ip"

# 2FA (TOTP): noto'g'ri kod kiritilsa keyingi urinish kechiktiriladi (django-otp o'z throttle'i).
OTP_TOTP_ISSUER = "Portfolio admin"
OTP_TOTP_THROTTLE_FACTOR = 1
OTP_STATIC_THROTTLE_FACTOR = 1

# --- Fayllar ------------------------------------------------------------------------------------

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(env_str("MEDIA_ROOT", str(BASE_DIR / "media")))

# JSON so'rovlar kichik; rasm yuklash faqat adminda (fayllar bu limitga kirmaydi).
DATA_UPLOAD_MAX_MEMORY_SIZE = 256 * 1024
DATA_UPLOAD_MAX_NUMBER_FIELDS = 2000  # admin inline formalari uchun

# --- DRF ----------------------------------------------------------------------------------------

REST_FRAMEWORK = {
    # Hamma narsa anonim: login, JWT, ro'yxatdan o'tish yo'q.
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "UNAUTHENTICATED_USER": None,
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_PAGINATION_CLASS": None,
    "DEFAULT_THROTTLE_CLASSES": ["apps.common.throttles.ReadThrottle"],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.common.exceptions.api_exception_handler",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Portfolio API",
    "DESCRIPTION": (
        "Portfolio saytning ommaviy (faqat o'qish) API'si va aloqa formasi. "
        "Barcha endpointlar anonim; faqat e'lon qilingan kontent qaytadi."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SCHEMA_PATH_PREFIX": r"/api/v1",
    "COMPONENT_SPLIT_REQUEST": True,
    # Swagger UI fayllari o'zimizdan (CDN yo'q, CSP qattiq qoladi)
    "SWAGGER_UI_DIST": "SIDECAR",
    "SWAGGER_UI_FAVICON_HREF": "SIDECAR",
    "REDOC_DIST": "SIDECAR",
}

# --- Throttle (env orqali sozlanadi) ------------------------------------------------------------

READ_THROTTLE_RATE = env_str("READ_THROTTLE_RATE", "120/min")
CONTACT_THROTTLE_RATES = {
    "contact_minute": env_str("CONTACT_THROTTLE_MINUTE", "2/min"),
    "contact_hour": env_str("CONTACT_THROTTLE_HOUR", "5/hour"),
    # IP'dan qat'i nazar umumiy chegara: Telegram chatini suv bosishdan himoya
    "contact_day_global": env_str("CONTACT_THROTTLE_DAY_GLOBAL", "100/day"),
}

# Reverse proxy (Caddy) soni. Haqiqiy IP: X-Forwarded-For ning oxiridan N-chi element.
NUM_PROXIES = env_int("NUM_PROXIES", 1)

PUBLIC_CACHE_SECONDS = env_int("PUBLIC_CACHE_SECONDS", 300)

# --- Kontakt / Telegram -------------------------------------------------------------------------

# Token va chat ID faqat serverdagi .env da; chatga/gitga yozilmaydi.
TELEGRAM_BOT_TOKEN = env_str("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = env_str("TELEGRAM_CHAT_ID")
TELEGRAM_TIMEOUT = env_int("TELEGRAM_TIMEOUT", 5)
TELEGRAM_MAX_ATTEMPTS = env_int("TELEGRAM_MAX_ATTEMPTS", 5)

# --- CORS ---------------------------------------------------------------------------------------

CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS")
CORS_ALLOW_METHODS = ["GET", "POST", "OPTIONS"]
CORS_ALLOW_HEADERS = ["accept", "content-type"]  # API anonim: authorization/cookie kerak emas
CORS_ALLOW_CREDENTIALS = False  # API anonim, cookie yuborilmaydi
CORS_URLS_REGEX = r"^/api/.*$"

# --- CSP (django-csp 4) -------------------------------------------------------------------------

CONTENT_SECURITY_POLICY = {
    "DIRECTIVES": {
        "default-src": [SELF],
        "script-src": [SELF],
        "style-src": [SELF],
        "img-src": [SELF, "data:"],
        "font-src": [SELF],
        "connect-src": [SELF],
        "object-src": [NONE],
        "base-uri": [SELF],
        "form-action": [SELF],
        "frame-ancestors": [NONE],
    }
}

# --- Kesh (throttle hisoblagichlari barcha gunicorn worker'lar uchun umumiy bo'lishi kerak) ------

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "django_cache",
    }
}

# --- Maxfiylik ----------------------------------------------------------------------------------


def derive_ip_hash_key(secret_key: str) -> str:
    return hashlib.sha256(f"ip-hash:{secret_key}".encode()).hexdigest()


# --- Loglar -------------------------------------------------------------------------------------
# Telegram URL'ida bot token bor (/bot<TOKEN>/sendMessage). urllib3 DEBUG darajasida URL'ni yozadi,
# shuning uchun ularni WARNING dan pastga tushirmaymiz.

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"plain": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "plain"}},
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "urllib3": {"level": "WARNING", "propagate": True},
        "requests": {"level": "WARNING", "propagate": True},
        "django.security.DisallowedHost": {"level": "ERROR", "propagate": True},
    },
}
