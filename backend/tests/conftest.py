import io

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django_otp import DEVICE_ID_SESSION_KEY
from django_otp.plugins.otp_totp.models import TOTPDevice
from PIL import Image
from rest_framework.test import APIClient

from apps.portfolio.models import Project, Skill

TELEGRAM_TOKEN = "123456789:AAFake-Secret-Token_value"


@pytest.fixture(autouse=True)
def _isolate(db, settings, tmp_path):
    """Har test: toza kesh (throttle), alohida media papka."""
    cache.clear()
    settings.MEDIA_ROOT = tmp_path / "media"
    yield
    cache.clear()


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def telegram_on(settings):
    settings.TELEGRAM_BOT_TOKEN = TELEGRAM_TOKEN
    settings.TELEGRAM_CHAT_ID = "42"
    return TELEGRAM_TOKEN


def make_project(slug="demo", **kwargs):
    defaults = {"title_uz": f"{slug} uz", "title_en": f"{slug} en", "is_published": True}
    return Project.objects.create(slug=slug, **{**defaults, **kwargs})


def make_skill(slug="python", **kwargs):
    defaults = {"name_uz": slug.title(), "name_en": slug.title(), "category": "backend"}
    return Skill.objects.create(slug=slug, **{**defaults, **kwargs})


def image_file(fmt="PNG", size=(40, 30), name=None, exif=False, mode="RGB"):
    image = Image.new(mode, size, "navy")
    buffer = io.BytesIO()
    kwargs = {}
    if exif:
        data = Image.Exif()
        data[0x010F] = "SecretCameraMaker"  # Make
        data[0x0112] = 1  # Orientation
        kwargs["exif"] = data
    image.save(buffer, format=fmt, **kwargs)
    extension = {"PNG": "png", "JPEG": "jpg", "WEBP": "webp"}[fmt]
    return SimpleUploadedFile(name or f"photo.{extension}", buffer.getvalue())


@pytest.fixture
def owner(db):
    return get_user_model().objects.create_superuser(
        "owner", "owner@example.com", "S0me-Very-Long-Pass!"
    )


@pytest.fixture
def otp_device(owner):
    return TOTPDevice.objects.create(user=owner, name="test", confirmed=True)


@pytest.fixture
def admin_client(client, owner, otp_device):
    """Parol + TOTP bilan to'liq tasdiqlangan admin sessiyasi."""
    client.force_login(owner)
    session = client.session
    session[DEVICE_ID_SESSION_KEY] = otp_device.persistent_id
    session.save()
    return client
