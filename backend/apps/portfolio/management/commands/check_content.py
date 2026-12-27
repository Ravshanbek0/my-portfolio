"""Kontent to'liqligini tekshiradi: asosiy loyihalarning case study'si, cover rasm, profil."""

from django.core.management.base import BaseCommand, CommandError

from apps.portfolio.models import Profile, Project


class Command(BaseCommand):
    help = "To'liq bo'lmagan e'lon qilingan kontentni ro'yxatlaydi."

    def add_arguments(self, parser):
        parser.add_argument(
            "--strict", action="store_true", help="Muammo bo'lsa xato kodi bilan chiqish"
        )

    def handle(self, *args, strict: bool, **options):
        problems: list[str] = []

        if Profile.load() is None:
            problems.append("Profil yaratilmagan (API /profile/ 404 qaytaradi).")

        for project in Project.objects.published().order_by("order"):
            if project.is_main and not project.case_study_complete:
                problems.append(
                    f"{project.slug}: asosiy loyiha, lekin case study to'liq emas "
                    "(arxitektura, ma'lumot oqimi, muammo, yechim: ikkala tilda)."
                )
            if project.is_main and project.case_study_complete and not project.case_study_reviewed:
                problems.append(
                    f"{project.slug}: case study yozilgan, lekin hali 'reviewed' emas (saytda yashirin)."
                )
            if not project.images.filter(is_cover=True).exists():
                problems.append(f"{project.slug}: cover rasm yo'q.")

        if not problems:
            self.stdout.write(self.style.SUCCESS("Hammasi joyida."))
            return
        for problem in problems:
            self.stdout.write(self.style.WARNING(f"- {problem}"))
        if strict:
            raise CommandError(f"{len(problems)} ta muammo topildi.")
