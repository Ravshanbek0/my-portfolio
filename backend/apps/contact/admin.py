from django.contrib import admin, messages

from .models import ContactMessage
from .services import deliver


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    """Xabarlar faqat API orqali keladi: qo'shib bo'lmaydi, kontent o'zgartirilmaydi (faqat 'o'qilgan')."""

    list_display = [
        "created_at",
        "name",
        "email",
        "locale",
        "is_read",
        "telegram_status",
        "telegram_attempts",
    ]
    list_filter = ["is_read", "telegram_status", "locale"]
    search_fields = ["name", "email", "message"]
    date_hierarchy = "created_at"
    actions = ["mark_as_read", "retry_telegram"]
    fields = [
        "created_at",
        "name",
        "email",
        "locale",
        "message",
        "is_read",
        "telegram_status",
        "telegram_attempts",
        "telegram_last_error",
        "telegram_sent_at",
        "ip_hash",
        "user_agent",
    ]
    readonly_fields = [f for f in fields if f != "is_read"]

    def has_add_permission(self, request):
        return False

    @admin.action(description="Mark selected as read")
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f"{updated} message(s) marked as read.")

    @admin.action(description="Resend to Telegram")
    def retry_telegram(self, request, queryset):
        ids = list(queryset.exclude(telegram_status="sent").values_list("pk", flat=True))
        sent = sum(1 for pk in ids if deliver(pk, force=True))
        level = messages.SUCCESS if sent == len(ids) else messages.WARNING
        self.message_user(
            request, f"Telegram: {sent} of {len(ids)} sent. Check status and last error.", level
        )
