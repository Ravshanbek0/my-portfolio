"""Telegram Bot API klienti.

MUHIM: so'rov URL'ida bot token bor (`/bot<TOKEN>/sendMessage`) va `requests` xatolari URL'ni matnga
qo'shadi. Shu sababli bu moduldan tashqariga faqat `TelegramError(kind)` chiqadi, `kind` esa xato
klassi nomi yoki `http_<status>`. Asl istisno ZANJIRGA ULANMAYDI (except blokidan tashqarida ko'tariladi),
shuning uchun u log, traceback yoki bazaga tushib qolmaydi.
"""

from __future__ import annotations

import requests
from django.conf import settings

MAX_TEXT = 4096
API_URL = "https://api.telegram.org/bot{token}/sendMessage"


class TelegramError(Exception):
    def __init__(self, kind: str):
        super().__init__(kind)
        self.kind = kind


def is_configured() -> bool:
    return bool(settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID)


def send_message(text: str) -> None:
    """Oddiy matn (parse_mode yo'q: foydalanuvchi matni HTML/Markdown sifatida talqin qilinmaydi)."""
    failure: str | None = None
    try:
        response = requests.post(
            API_URL.format(token=settings.TELEGRAM_BOT_TOKEN),
            json={
                "chat_id": settings.TELEGRAM_CHAT_ID,
                "text": text[:MAX_TEXT],
                "disable_web_page_preview": True,
            },
            timeout=settings.TELEGRAM_TIMEOUT,
        )
        if response.status_code != 200:
            failure = f"http_{response.status_code}"
    except requests.RequestException as exc:
        failure = type(exc).__name__
    except Exception as exc:
        failure = type(exc).__name__
    if failure:
        raise TelegramError(failure[:100])
