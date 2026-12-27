"""Mijoz IP'sini aniqlash va maxfiy hash.

Reverse proxy (Caddy) `X-Forwarded-For` ga haqiqiy mijoz manzilini OXIRIGA qo'shadi. Mijoz o'zi yuborgan
oldingi qiymatlarga ishonib bo'lmaydi, shuning uchun NUM_PROXIES ta proxy bo'lsa oxiridan N-chi
element olinadi. NUM_PROXIES noto'g'ri qo'yilsa yo hamma bitta IP bo'lib qoladi, yo IP soxtalashadi.
"""

from __future__ import annotations

import hashlib
import hmac
import ipaddress

from django.conf import settings
from django.http import HttpRequest


def _valid(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
    except ValueError:
        return False
    return True


def get_client_ip(request: HttpRequest) -> str:
    remote = request.META.get("REMOTE_ADDR", "") or ""
    proxies = settings.NUM_PROXIES
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if not proxies or not forwarded:
        return remote

    addresses = [part.strip() for part in forwarded.split(",") if part.strip()]
    if not addresses:
        return remote
    candidate = addresses[-min(proxies, len(addresses))]
    return candidate if _valid(candidate) else remote


def hash_ip(ip: str) -> str:
    """HMAC-SHA256: bazada xom IP saqlanmaydi, lekin bir mijozni takror aniqlash mumkin."""
    return hmac.new(settings.IP_HASH_KEY.encode(), ip.encode(), hashlib.sha256).hexdigest()
