"""Yuborilmagan (pending/failed) xabarlarni Telegramga qayta yuboradi. Cron/systemd timer: har 5 daqiqa."""

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.contact import telegram
from apps.contact.models import ContactMessage
from apps.contact.services import deliver


class Command(BaseCommand):
    help = "Yuborilmagan kontakt xabarlarini Telegramga qayta yuboradi (urinishlar limitigacha)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit", type=int, default=50, help="Bir ishga tushirishda ko'pi bilan nechta"
        )

    def handle(self, *args, limit, **options):
        if not telegram.is_configured():
            self.stdout.write(
                self.style.WARNING(
                    "TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID sozlanmagan: hech narsa yuborilmadi."
                )
            )
            return

        ids = list(
            ContactMessage.objects.exclude(telegram_status=ContactMessage.TelegramStatus.SENT)
            .filter(telegram_attempts__lt=settings.TELEGRAM_MAX_ATTEMPTS)
            .order_by("created_at")
            .values_list("pk", flat=True)[:limit]
        )
        sent = sum(1 for pk in ids if deliver(pk))
        self.stdout.write(f"Ko'rilgan: {len(ids)}, yuborilgan: {sent}, xato: {len(ids) - sent}")
