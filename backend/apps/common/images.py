"""Rasm yuklashni tekshirish va tozalash.

Kengaytma va Content-Type'ga ISHONILMAYDI: fayl Pillow bilan haqiqatan dekodlanadi. SVG qabul
qilinmaydi (XSS xavfi). Saqlashdan oldin rasm qayta kodlanadi, shunda EXIF (GPS va h.k.) tushib qoladi.
"""

from __future__ import annotations

import io
import uuid
import warnings

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_SIDE = 6000
# Dekompressiya bombasidan himoya: Pillow shu chegaradan oshganda ogohlantiradi (biz xatoga aylantiramiz)
Image.MAX_IMAGE_PIXELS = MAX_IMAGE_SIDE * MAX_IMAGE_SIDE

ALLOWED_FORMATS = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}


def _is_committed(file) -> bool:
    """Bazada allaqachon saqlangan fayl (qayta tekshirish va qayta kodlash kerak emas)."""
    return bool(getattr(file, "_committed", False))


def validate_image_upload(file) -> None:
    if not file or _is_committed(file):
        return
    if file.size > MAX_IMAGE_BYTES:
        raise ValidationError(
            "Image is too large (max %(mb)d MB).", code="file_too_large", params={"mb": 5}
        )
    try:
        file.seek(0)
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            image = Image.open(file)
            image_format = image.format
            if image_format not in ALLOWED_FORMATS:
                raise ValidationError(
                    "Only JPEG, PNG and WebP images are allowed.", code="invalid_image_format"
                )
            if max(image.size) > MAX_IMAGE_SIDE:
                raise ValidationError(
                    "Image is too large (max %(px)d px per side).",
                    code="image_dimensions",
                    params={"px": MAX_IMAGE_SIDE},
                )
            image.load()  # to'liq dekodlash: buzuq/soxta fayl shu yerda yiqiladi
    except ValidationError:
        raise
    except (
        UnidentifiedImageError,
        OSError,
        SyntaxError,
        ValueError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ) as exc:
        raise ValidationError("Upload a valid image.", code="invalid_image") from exc
    finally:
        file.seek(0)


def sanitize_image(file) -> ContentFile:
    """Yangi yuklangan rasmni EXIF'siz qayta kodlaydi (nomi UUID)."""
    file.seek(0)
    image = Image.open(file)
    image_format = image.format
    image = ImageOps.exif_transpose(image)  # yo'nalishni piksellarga qo'llaydi
    buffer = io.BytesIO()
    save_kwargs: dict = {}
    if image_format == "JPEG":
        if image.mode not in {"RGB", "L"}:
            image = image.convert("RGB")
        save_kwargs = {"quality": 90, "optimize": True}
    elif image_format == "WEBP":
        save_kwargs = {"quality": 90}
    elif image_format == "PNG":
        save_kwargs = {"optimize": True}
    image.save(buffer, format=image_format, **save_kwargs)  # exif/pnginfo uzatilmaydi
    return ContentFile(buffer.getvalue(), name=f"{uuid.uuid4().hex}{ALLOWED_FORMATS[image_format]}")


def clean_uploaded_image(field_file) -> None:
    """Modelning `save()` ida chaqiriladi: yangi yuklangan bo'lsa tozalab qayta yozadi."""
    if field_file and not _is_committed(field_file):
        clean = sanitize_image(field_file)
        field_file.save(clean.name, clean, save=False)
