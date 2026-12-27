"""Boshlang'ich kontentni JSON'dan yuklaydi (frontend `snapshot.json` shaklida).

Standart holatda faqat YO'Q yozuvlarni yaratadi va mavjudlarga tegmaydi (adminda qilingan tahrirlar
yo'qolmasin). `--update` mavjudlarni fayldagi qiymatlar bilan ustidan yozadi.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.portfolio.models import Experience, Profile, Project, Skill

DEFAULT_FILE = Path(__file__).resolve().parents[2] / "seed" / "portfolio.json"


def _month(value: str | None) -> date | None:
    if not value:
        return None
    year, month = value.split("-")
    return date(int(year), int(month), 1)


def _l10n(data: dict, name: str, key: str | None = None) -> dict:
    source = data.get(key or name) or {}
    return {f"{name}_uz": source.get("uz", ""), f"{name}_en": source.get("en", "")}


class Command(BaseCommand):
    help = "Kontentni seed faylidan yuklaydi (standart: apps/portfolio/seed/portfolio.json)."

    def add_arguments(self, parser):
        parser.add_argument("--file", type=Path, default=DEFAULT_FILE)
        parser.add_argument(
            "--update",
            action="store_true",
            help="Mavjud yozuvlarni ham fayl qiymatlari bilan yangilash",
        )

    def handle(self, *args, file: Path, update: bool, **options):
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise CommandError(f"Seed faylini o'qib bo'lmadi: {file} ({exc})") from exc

        self.update = update
        self.counts: dict[str, list[int]] = {}
        with transaction.atomic():
            self._profile(data.get("profile") or {})
            self._experience(data.get("experience") or [])
            skills = self._skills(data.get("skills") or [])
            self._projects(data.get("projects") or [], skills)

        for name, (created, updated) in self.counts.items():
            self.stdout.write(f"{name}: yaratildi {created}, yangilandi {updated}")

    def _save(self, label: str, model, lookup: dict, values: dict):
        if self.update:
            obj, created = model.objects.update_or_create(**lookup, defaults=values)
        else:
            obj, created = model.objects.get_or_create(**lookup, defaults=values)
        stats = self.counts.setdefault(label, [0, 0])
        stats[0 if created else 1] += 1 if created or self.update else 0
        return obj, created

    def _profile(self, profile: dict):
        if not profile:
            return
        values = {
            "full_name": profile.get("full_name", ""),
            **_l10n(profile, "headline"),
            **_l10n(profile, "bio"),
            **_l10n(profile, "location"),
            "public_email": profile.get("public_email", ""),
            "telegram_username": profile.get("telegram_username", "").lstrip("@"),
            "github_url": profile.get("github_url", ""),
            "linkedin_url": profile.get("linkedin_url", ""),
            "youtube_url": profile.get("youtube_url", ""),
        }
        if self.update:
            Profile.objects.update_or_create(pk=1, defaults=values)
            self.counts["profile"] = [0, 1]
        elif not Profile.objects.filter(pk=1).exists():
            Profile.objects.create(pk=1, **values)
            self.counts["profile"] = [1, 0]
        else:
            self.counts["profile"] = [0, 0]

    def _experience(self, items: list[dict]):
        for item in items:
            start = _month(item.get("start"))
            values = {
                **_l10n(item, "title"),
                **_l10n(item, "note"),
                "projects": item.get("projects", []),
                "end": _month(item.get("end")),
                "order": item.get("order", 0),
            }
            self._save(
                "experience",
                Experience,
                {"kind": item["kind"], "organization": item["organization"], "start": start},
                values,
            )

    def _skills(self, items: list[dict]) -> dict[str, Skill]:
        result = {}
        for item in items:
            values = {
                **_l10n(item, "name"),
                **_l10n(item, "note"),
                "category": item["category"],
                "order": item.get("order", 0),
            }
            skill, _ = self._save("skills", Skill, {"slug": item["id"]}, values)
            result[item["id"]] = skill
        return result

    def _projects(self, items: list[dict], skills: dict[str, Skill]):
        for item in items:
            links = item.get("links") or {}
            case_study = item.get("case_study") or {}
            architecture = case_study.get("architecture") or {}
            data_flow = case_study.get("data_flow") or {}
            values = {
                **_l10n(item, "title"),
                **_l10n(item, "summary"),
                **_l10n(item, "description"),
                **_l10n(item, "role"),
                "year": item.get("year"),
                "status": item.get("status") or "",
                "is_main": bool(item.get("is_main")),
                "is_published": True,
                "order": item.get("order", 0),
                "live_url": links.get("live") or "",
                "source_url": links.get("source") or "",
                "docs_url": links.get("docs") or "",
                "case_study_reviewed": bool(case_study.get("reviewed", False)),
                "architecture": (
                    {"nodes": architecture.get("nodes", []), "edges": architecture.get("edges", [])}
                    if architecture
                    else {}
                ),
                "data_flow_uz": "\n".join(data_flow.get("uz", [])),
                "data_flow_en": "\n".join(data_flow.get("en", [])),
                **_l10n(case_study, "challenge"),
                **_l10n(case_study, "solution"),
            }
            project, created = self._save("projects", Project, {"slug": item["slug"]}, values)
            if created or self.update:
                unknown = [s for s in item.get("skills", []) if s not in skills]
                if unknown:
                    raise CommandError(f"{item['slug']}: noma'lum skill id'lar: {unknown}")
                project.skills.set([skills[slug] for slug in item.get("skills", [])])
