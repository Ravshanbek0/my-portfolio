"""Lokal ishlab chiqish. Production'da ishlatilmaydi."""

from config.env import env_int, env_list, env_str, parse_database_url

from .base import *
from .base import BASE_DIR, derive_ip_hash_key

DEBUG = True
SECRET_KEY = env_str("SECRET_KEY", "dev-only-insecure-key-not-for-production")
IP_HASH_KEY = env_str("IP_HASH_KEY") or derive_ip_hash_key(SECRET_KEY)
ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]")
ADMIN_URL = env_str("ADMIN_URL", "dev-admin").strip("/")

# Dev'da proxy yo'q (aks holda X-Forwarded-For soxtalashtirilishi mumkin).
NUM_PROXIES = env_int("NUM_PROXIES", 0)

# DATABASE_URL berilmasa sodda sqlite fayl (Postgres uchun docker-compose'dagi URL'ni bering).
DATABASES = {
    "default": parse_database_url(env_str("DATABASE_URL", "sqlite:///db.sqlite3"), BASE_DIR),
}

CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173",
)

CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
