"""Ommaviy API shakllari. Frontend kontrakti: frontend/src/types.ts (matnlar {uz, en}, bo'sh havola = null)."""

from __future__ import annotations

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.common.serializers import L10nField

from .models import Experience, Profile, Project, ProjectImage, Skill

NULLABLE_STRING = {"type": "string", "nullable": True}
NULLABLE_URL = {"type": "string", "format": "uri", "nullable": True}


def _absolute(serializer: serializers.Serializer, file_field) -> str | None:
    if not file_field:
        return None
    url = file_field.url
    request = serializer.context.get("request")
    return request.build_absolute_uri(url) if request else url


def _lines(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


class ProfileSerializer(serializers.ModelSerializer):
    headline = L10nField("headline")
    bio = L10nField("bio")
    location = L10nField("location")
    avatar = serializers.SerializerMethodField()
    resume = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = [
            "full_name",
            "headline",
            "bio",
            "location",
            "public_email",
            "telegram_username",
            "github_url",
            "linkedin_url",
            "youtube_url",
            "avatar",
            "resume",
        ]

    @extend_schema_field(NULLABLE_URL)
    def get_avatar(self, obj):
        return _absolute(self, obj.avatar)

    @extend_schema_field(
        {
            "type": "object",
            "properties": {"uz": NULLABLE_URL, "en": NULLABLE_URL},
            "required": ["uz", "en"],
        }
    )
    def get_resume(self, obj):
        return {"uz": _absolute(self, obj.resume_uz), "en": _absolute(self, obj.resume_en)}


class ExperienceSerializer(serializers.ModelSerializer):
    title = L10nField("title")
    note = L10nField("note")
    start = serializers.SerializerMethodField()
    end = serializers.SerializerMethodField()

    class Meta:
        model = Experience
        fields = ["kind", "organization", "title", "note", "projects", "start", "end", "order"]

    @extend_schema_field({"type": "string", "pattern": r"^\d{4}-\d{2}$", "nullable": True})
    def get_start(self, obj):
        return obj.start.strftime("%Y-%m") if obj.start else None

    @extend_schema_field({"type": "string", "pattern": r"^\d{4}-\d{2}$", "nullable": True})
    def get_end(self, obj):
        return obj.end.strftime("%Y-%m") if obj.end else None


class SkillSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="slug", read_only=True)
    name = L10nField("name")
    note = L10nField("note")

    class Meta:
        model = Skill
        fields = ["id", "name", "note", "category", "order"]


class ProjectImageSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()
    alt = L10nField("alt")

    class Meta:
        model = ProjectImage
        fields = ["url", "width", "height", "alt", "is_cover"]

    def get_url(self, obj) -> str:
        return _absolute(self, obj.image)


class LinksSerializer(serializers.Serializer):
    live = serializers.URLField(allow_null=True)
    source = serializers.URLField(allow_null=True)
    docs = serializers.URLField(allow_null=True)


class ProjectSerializer(serializers.ModelSerializer):
    """Ro'yxat uchun qisqa shakl. Skill'lar va rasmlar faqat e'lon qilinganlari (view'dagi prefetch)."""

    title = L10nField("title")
    summary = L10nField("summary")
    role = L10nField("role")
    status = serializers.SerializerMethodField()
    skills = serializers.SerializerMethodField()
    links = serializers.SerializerMethodField()
    images = ProjectImageSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = [
            "slug",
            "title",
            "summary",
            "role",
            "year",
            "status",
            "is_main",
            "order",
            "skills",
            "links",
            "images",
        ]

    @extend_schema_field(
        {"type": "string", "enum": [c for c, _ in Project.Status.choices], "nullable": True}
    )
    def get_status(self, obj):
        return obj.status or None

    @extend_schema_field(serializers.ListField(child=serializers.SlugField()))
    def get_skills(self, obj):
        return [skill.slug for skill in obj.skills.all()]

    @extend_schema_field(LinksSerializer)
    def get_links(self, obj):
        return {
            "live": obj.live_url or None,
            "source": obj.source_url or None,
            "docs": obj.docs_url or None,
        }


class DiagramNodeSerializer(serializers.Serializer):
    id = serializers.CharField()
    kind = serializers.ChoiceField(choices=["client", "api", "service", "db", "external", "worker"])
    x = serializers.IntegerField()
    y = serializers.IntegerField()
    label = serializers.JSONField()


# `from` Python'da zaxira so'z, shuning uchun sinf `type()` bilan yaratiladi (sxemada "from" nomi bilan chiqadi)
DiagramEdgeSerializer = type(
    "DiagramEdgeSerializer",
    (serializers.Serializer,),
    {
        "from": serializers.CharField(),
        "to": serializers.CharField(),
        "label": serializers.JSONField(required=False),
        "bidirectional": serializers.BooleanField(required=False),
    },
)


class ArchitectureSerializer(serializers.Serializer):
    nodes = DiagramNodeSerializer(many=True)
    edges = DiagramEdgeSerializer(many=True)


class CaseStudySerializer(serializers.Serializer):
    """Faqat hujjat uchun: haqiqiy qiymatni ProjectDetailSerializer.get_case_study yig'adi."""

    reviewed = serializers.BooleanField()
    architecture = ArchitectureSerializer()
    data_flow = serializers.JSONField()
    challenge = serializers.JSONField()
    solution = serializers.JSONField()


class ProjectDetailSerializer(ProjectSerializer):
    description = L10nField("description")
    case_study = serializers.SerializerMethodField()

    class Meta(ProjectSerializer.Meta):
        fields = [*ProjectSerializer.Meta.fields, "description", "case_study"]

    @extend_schema_field(CaseStudySerializer(allow_null=True))
    def get_case_study(self, obj):
        # Egasi tasdiqlamagan qoralama ommaga chiqmaydi; bo'sh case study ham null.
        if not obj.case_study_reviewed or not obj.has_case_study_content:
            return None
        architecture = obj.architecture or {}
        return {
            "reviewed": True,
            "architecture": {
                "nodes": architecture.get("nodes", []),
                "edges": architecture.get("edges", []),
            },
            "data_flow": {"uz": _lines(obj.data_flow_uz), "en": _lines(obj.data_flow_en)},
            "challenge": {"uz": obj.challenge_uz, "en": obj.challenge_en},
            "solution": {"uz": obj.solution_uz, "en": obj.solution_en},
        }
