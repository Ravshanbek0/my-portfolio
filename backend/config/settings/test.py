"""pytest uchun. DATABASE_URL berilsa (CI'da Postgres) o'sha ishlatiladi, bo'lmasa xotiradagi sqlite."""

from config.env import env_str, parse_database_url

from .base import *
from .base import BASE_DIR, derive_ip_hash_key

DEBUG = False
SECRET_KEY = "test-secret-key-not-used-anywhere-else-0123456789abcdef"
IP_HASH_KEY = derive_ip_hash_key(SECRET_KEY)
ALLOWED_HOSTS = ["testserver", "localhost"]
ADMIN_URL = "test-admin"
NUM_PROXIES = 1

DATABASES = {
    "default": parse_database_url(env_str("DATABASE_URL", "sqlite:///:memory:"), BASE_DIR),
}

CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]  # testlar tez bo'lsin
CORS_ALLOWED_ORIGINS = ["https://portfolio.example"]

TELEGRAM_BOT_TOKEN = ""
TELEGRAM_CHAT_ID = ""
