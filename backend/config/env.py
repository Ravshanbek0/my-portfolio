"""Muhit o'zgaruvchilarini o'qish yordamchilari (qo'shimcha kutubxonasiz)."""

from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from django.core.exceptions import ImproperlyConfigured

_TRUE = {"1", "true", "yes", "on"}
_FALSE = {"0", "false", "no", "off", ""}


def env_str(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def env_required(name: str) -> str:
    value = env_str(name)
    if not value:
        raise ImproperlyConfigured(f"Muhit o'zgaruvchisi majburiy: {name}")
    return value


def env_bool(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    value = raw.strip().lower()
    if value in _TRUE:
        return True
    if value in _FALSE:
        return False
    raise ImproperlyConfigured(
        f"{name} mantiqiy qiymat bo'lishi kerak (true/false), berilgan: {raw!r}"
    )


def env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ImproperlyConfigured(f"{name} butun son bo'lishi kerak, berilgan: {raw!r}") from exc


def env_list(name: str, default: str = "") -> list[str]:
    """Vergul bilan ajratilgan ro'yxat; bo'sh elementlar tashlanadi."""
    raw = os.environ.get(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


def parse_database_url(url: str, base_dir: Path) -> dict:
    """`postgres://user:pass@host:5432/db?sslmode=require` yoki `sqlite:///file.db` -> Django DATABASES yozuvi."""
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()

    if scheme in {"postgres", "postgresql", "pgsql"}:
        config: dict = {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": unquote(parsed.path.lstrip("/")),
            "USER": unquote(parsed.username or ""),
            "PASSWORD": unquote(parsed.password or ""),
            "HOST": parsed.hostname or "",
            "PORT": str(parsed.port or ""),
            "CONN_MAX_AGE": 60,
            "CONN_HEALTH_CHECKS": True,
        }
        # sslmode, channel_binding va h.k. (masalan, boshqariladigan Postgres xizmatlari uchun)
        options = {key: values[-1] for key, values in parse_qs(parsed.query).items()}
        if options:
            config["OPTIONS"] = options
        if not config["NAME"]:
            raise ImproperlyConfigured("DATABASE_URL da baza nomi yo'q")
        return config

    if scheme == "sqlite":
        name = unquote(parsed.path)[1:]  # "sqlite:///x.db" -> "x.db"; mutlaq yo'l uchun 4 ta slash
        if not name:
            raise ImproperlyConfigured("DATABASE_URL (sqlite) da fayl nomi yo'q")
        if name != ":memory:" and not Path(name).is_absolute():
            name = str(base_dir / name)
        return {"ENGINE": "django.db.backends.sqlite3", "NAME": name}

    raise ImproperlyConfigured(f"DATABASE_URL sxemasi qo'llab-quvvatlanmaydi: {scheme!r}")
