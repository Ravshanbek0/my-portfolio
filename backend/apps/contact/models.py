from django.db import models


class ContactMessage(models.Model):
    class Locale(models.TextChoices):
        UZ = "uz", "Uzbek"
        EN = "en", "English"

    class TelegramStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        SENT = "sent", "Sent"
        FAILED = "failed", "Failed"

    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    locale = models.CharField(max_length=2, choices=Locale.choices, default=Locale.UZ)
    ip_hash = models.CharField(
        max_length=64, blank=True, help_text="HMAC-SHA256; xom IP saqlanmaydi."
    )
    user_agent = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)

    # "Outbox": ustunning o'zi navbat vazifasini bajaradi (Celery/Redis kerak emas)
    telegram_status = models.CharField(
        max_length=10, choices=TelegramStatus.choices, default=TelegramStatus.PENDING
    )
    telegram_attempts = models.PositiveSmallIntegerField(default=0)
    telegram_last_error = models.CharField(
        max_length=100, blank=True, help_text="Faqat xato turi (token/URL hech qachon yozilmaydi)."
    )
    telegram_sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            # Yuborilmaganlarni tez topish (qayta urinish uchun); `sent` bo'lganlar indeksga kirmaydi
            models.Index(
                fields=["telegram_status", "created_at"],
                condition=~models.Q(telegram_status="sent"),
                name="contact_unsent_idx",
            )
        ]

    def __str__(self) -> str:
        return f"{self.name} <{self.email}> ({self.created_at:%Y-%m-%d})"
