"""Admin foydalanuvchi uchun TOTP (2FA) qurilmasini yaratadi va authenticator ilovasi uchun URI chiqaradi.

QR'siz ishlaydi: `otpauth://` havolasini yoki kalitni authenticator ilovasiga qo'lda kiriting.
Sir faqat shu buyruq natijasida ko'rinadi, uni terminaldan tashqariga saqlamang/yubormang.
"""

import base64

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django_otp.plugins.otp_static.models import StaticDevice, StaticToken
from django_otp.plugins.otp_totp.models import TOTPDevice


class Command(BaseCommand):
    help = "Foydalanuvchi uchun TOTP qurilma (va ixtiyoriy zaxira kodlar) yaratadi."

    def add_arguments(self, parser):
        parser.add_argument("username")
        parser.add_argument(
            "--reset", action="store_true", help="Mavjud qurilmalarni o'chirib qayta yaratish"
        )
        parser.add_argument(
            "--backup-codes",
            type=int,
            default=0,
            metavar="N",
            help="N ta bir martalik zaxira kod yaratish",
        )

    def handle(self, *args, username: str, reset: bool, backup_codes: int, **options):
        user_model = get_user_model()
        try:
            user = user_model.objects.get(**{user_model.USERNAME_FIELD: username})
        except user_model.DoesNotExist as exc:
            raise CommandError(f"Foydalanuvchi topilmadi: {username}") from exc
        if not (user.is_active and user.is_staff):
            raise CommandError("Foydalanuvchi faol va is_staff bo'lishi kerak.")

        existing = TOTPDevice.objects.filter(user=user)
        if existing.exists() and not reset:
            raise CommandError("TOTP qurilma allaqachon bor. Almashtirish uchun --reset bering.")
        if reset:
            existing.delete()
            StaticDevice.objects.filter(user=user).delete()

        device = TOTPDevice.objects.create(user=user, name="authenticator", confirmed=True)
        self.stdout.write(self.style.SUCCESS("TOTP qurilma yaratildi."))
        self.stdout.write(f"URI (authenticator ilovasiga): {device.config_url}")
        self.stdout.write(
            f"Kalit (qo'lda kiritish uchun): {base64.b32encode(device.bin_key).decode()}"
        )

        if backup_codes > 0:
            static = StaticDevice.objects.create(user=user, name="backup", confirmed=True)
            self.stdout.write("Zaxira kodlar (har biri bir marta ishlaydi, xavfsiz joyda saqlang):")
            for _ in range(backup_codes):
                token = StaticToken.random_token()
                static.token_set.create(token=token)
                self.stdout.write(f"  {token}")
