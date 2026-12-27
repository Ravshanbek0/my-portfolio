"""Xabarni Telegramga yetkazish ("outbox"-lite: DB ustunlari navbat vazifasini bajaradi)."""

from __future__ import annotations

import logging

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.utils import timezone

from . import telegram
from .models import ContactMessage

logger = logging.getLogger(__name__)

Status = ContactMessage.TelegramStatus
HONEYPOT_COUNTER_KEY = "contact:honeypot_hits"


def format_message(message: ContactMessage) -> str:
    return (
        f"Yangi xabar #{message.pk}\n"
        f"Ism: {message.name}\n"
        f"Email: {message.email}\n"
        f"Til: {message.locale}\n\n"
        f"{message.message}"
    )


def record_honeypot_hit() -> None:
    """Bot yuborgan so'rov saqlanmaydi; faqat sanog'i logga yoziladi (keshdagi hisoblagich)."""
    cache.add(HONEYPOT_COUNTER_KEY, 0, timeout=None)
    try:
        count = cache.incr(HONEYPOT_COUNTER_KEY)
    except ValueError:
        cache.set(HONEYPOT_COUNTER_KEY, 1, timeout=None)
        count = 1
    logger.info("contact honeypot triggered (total=%s)", count)


def _attempt(message: ContactMessage) -> bool:
    if not telegram.is_configured():
        # Sozlanmagan: xabar `pending` bo'lib qoladi, urinish hisoblanmaydi (keyin sozlansa yuboriladi)
        message.telegram_last_error = "not_configured"
        message.save(update_fields=["telegram_last_error"])
        return False

    try:
        telegram.send_message(format_message(message))
    except telegram.TelegramError as error:
        message.telegram_status = Status.FAILED
        message.telegram_attempts += 1
        message.telegram_last_error = error.kind
        message.save(update_fields=["telegram_status", "telegram_attempts", "telegram_last_error"])
        logger.warning("telegram delivery failed for message %s: %s", message.pk, error.kind)
        return False

    message.telegram_status = Status.SENT
    message.telegram_attempts += 1
    message.telegram_last_error = ""
    message.telegram_sent_at = timezone.now()
    message.save(
        update_fields=[
            "telegram_status",
            "telegram_attempts",
            "telegram_last_error",
            "telegram_sent_at",
        ]
    )
    return True


def deliver(message_id: int, *, force: bool = False) -> bool:
    """Xabarni yuboradi. HECH QACHON istisno ko'tarmaydi: xabar bazada saqlangan, javob 201 bo'lishi kerak.

    Qator qulflanadi (skip_locked), shuning uchun cron bilan so'rov paytidagi yuborish ikki marta
    jo'natmaydi. `force=True` (admin "qayta yuborish") urinishlar limitini hisobga olmaydi.
    """
    try:
        with transaction.atomic():
            message = (
                ContactMessage.objects.select_for_update(skip_locked=True)
                .filter(pk=message_id)
                .first()
            )
            if message is None or message.telegram_status == Status.SENT:
                return False
            if not force and message.telegram_attempts >= settings.TELEGRAM_MAX_ATTEMPTS:
                return False
            return _attempt(message)
    except Exception:
        # Xato matni token tashimaydi (telegram.py faqat TelegramError chiqaradi)
        logger.exception("unexpected error while delivering message %s", message_id)
        return False
