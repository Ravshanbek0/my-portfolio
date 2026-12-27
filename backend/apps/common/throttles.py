"""Throttle'lar. Stavkalar Django sozlamalaridan HAR SO'ROVDA o'qiladi (env va testlarda o'zgartirish uchun)."""

from django.conf import settings
from rest_framework.throttling import SimpleRateThrottle

from .ip import get_client_ip


class _IpThrottle(SimpleRateThrottle):
    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": get_client_ip(request)}


class ReadThrottle(_IpThrottle):
    """Ommaviy GET'lar uchun zaxira chegara (standart 120/min)."""

    scope = "read"

    def get_rate(self):
        return settings.READ_THROTTLE_RATE


class _ContactThrottle(_IpThrottle):
    def get_rate(self):
        return settings.CONTACT_THROTTLE_RATES[self.scope]


class ContactMinuteThrottle(_ContactThrottle):
    scope = "contact_minute"


class ContactHourThrottle(_ContactThrottle):
    scope = "contact_hour"


class ContactGlobalDayThrottle(_ContactThrottle):
    """Barcha IP'lar uchun bitta hisoblagich."""

    scope = "contact_day_global"

    def get_cache_key(self, request, view):
        return self.cache_format % {"scope": self.scope, "ident": "all"}
