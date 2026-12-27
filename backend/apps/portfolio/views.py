"""Ommaviy (anonim, faqat o'qish) endpointlar. Hamma queryset `.published()` orqali o'tadi."""

from django.db import connection
from django.db.models import Prefetch
from django.utils.cache import add_never_cache_headers
from drf_spectacular.utils import OpenApiResponse, extend_schema, inline_serializer
from rest_framework import generics, serializers
from rest_framework.exceptions import NotFound
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.views import PublicCacheMixin

from .models import Experience, Profile, Project, Skill
from .serializers import (
    ExperienceSerializer,
    ProfileSerializer,
    ProjectDetailSerializer,
    ProjectSerializer,
    SkillSerializer,
)

TAG = ["portfolio"]


def published_projects():
    """Ichma-ich skill'lar ham faqat e'lon qilinganlari; rasmlar loyiha e'lon qilingan bo'lsa ommaviy."""
    return Project.objects.published().prefetch_related(
        Prefetch("skills", queryset=Skill.objects.published()), "images"
    )


@extend_schema(tags=TAG, summary="Profil (singleton)")
class ProfileView(PublicCacheMixin, generics.RetrieveAPIView):
    serializer_class = ProfileSerializer

    def get_object(self):
        profile = Profile.load()
        if profile is None:
            raise NotFound()
        return profile


@extend_schema(tags=TAG, summary="Tajriba va ta'lim vaqt chizig'i")
class ExperienceListView(PublicCacheMixin, generics.ListAPIView):
    serializer_class = ExperienceSerializer
    queryset = Experience.objects.published()


@extend_schema(tags=TAG, summary="E'lon qilingan ko'nikmalar")
class SkillListView(PublicCacheMixin, generics.ListAPIView):
    serializer_class = SkillSerializer
    queryset = Skill.objects.published()


@extend_schema(tags=TAG, summary="E'lon qilingan loyihalar (qisqa)")
class ProjectListView(PublicCacheMixin, generics.ListAPIView):
    serializer_class = ProjectSerializer

    def get_queryset(self):
        return published_projects()


@extend_schema(
    tags=TAG,
    summary="Loyiha (to'liq, case study bilan)",
    responses={
        200: ProjectDetailSerializer,
        404: OpenApiResponse(description="Topilmadi yoki e'lon qilinmagan"),
    },
)
class ProjectDetailView(PublicCacheMixin, generics.RetrieveAPIView):
    serializer_class = ProjectDetailSerializer
    lookup_field = "slug"

    def get_queryset(self):
        # E'lon qilinmagan loyiha 404 (403 emas): mavjudligi sezilmasin
        return published_projects()


@extend_schema(
    tags=["system"],
    summary="Sog'liq tekshiruvi (bazani tekshiradi)",
    responses={
        200: inline_serializer("HealthOk", {"status": serializers.CharField()}),
        503: inline_serializer("HealthError", {"status": serializers.CharField()}),
    },
)
class HealthView(APIView):
    throttle_classes: list = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            response = Response({"status": "error"}, status=503)
        else:
            response = Response({"status": "ok"})
        add_never_cache_headers(response)
        return response
