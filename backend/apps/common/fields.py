from django.db import models

from .validators import http_url_validator


class HttpUrlField(models.URLField):
    """Faqat http/https URL. Admin formasida sxemasiz kiritilsa https:// deb olinadi (Django 6 xatti-harakati)."""

    default_validators = [http_url_validator]

    def formfield(self, **kwargs):
        kwargs.setdefault("assume_scheme", "https")
        return super().formfield(**kwargs)
