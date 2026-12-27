from __future__ import annotations

import re
import unicodedata

from rest_framework import serializers

from .models import ContactMessage

# Bidi boshqaruv belgilari (matnni vizual aldash uchun ishlatiladi)
_BIDI = set("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


def clean_text(value: str, *, multiline: bool) -> str:
    """Null-bayt va boshqaruv belgilarini olib tashlaydi (satr uzilishi va tab multiline'da qoladi)."""
    kept = []
    for char in value:
        if char in _BIDI:
            continue
        if unicodedata.category(char) == "Cc":
            if multiline and char in "\n\t":
                kept.append(char)
            elif char in "\r\t\n" and not multiline:
                kept.append(" ")
            continue
        kept.append(char)
    text = "".join(kept)
    if multiline:
        return text.strip()
    return re.sub(r"\s+", " ", text).strip()


class CleanCharField(serializers.CharField):
    def __init__(self, *, multiline: bool = False, **kwargs):
        self.multiline = multiline
        super().__init__(**kwargs)

    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        # "\r\n" -> "\n", keyin tozalash; uzunlik tekshiruvi tozalangan qiymatda bajariladi
        return clean_text(value.replace("\r\n", "\n").replace("\r", "\n"), multiline=self.multiline)


class ContactSerializer(serializers.ModelSerializer):
    name = CleanCharField(min_length=2, max_length=100)
    email = serializers.EmailField(max_length=254)
    message = CleanCharField(min_length=10, max_length=2000, multiline=True)
    locale = serializers.ChoiceField(choices=ContactMessage.Locale.choices, default="uz")
    website = serializers.CharField(
        required=False,
        allow_blank=True,
        write_only=True,
        help_text="Honeypot: odam uchun ko'rinmaydi, DOIM bo'sh yuboring.",
    )

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "message", "locale", "website"]

    def create(self, validated_data):
        validated_data.pop("website", None)
        return super().create(validated_data)


class ContactReceivedSerializer(serializers.Serializer):
    status = serializers.CharField(default="received")
