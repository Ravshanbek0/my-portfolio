from django import forms
from django.contrib import admin, messages
from django.forms.models import BaseInlineFormSet

from .models import Experience, Profile, Project, ProjectImage, Skill


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    fieldsets = [
        ("Identity", {"fields": ["full_name", "headline_uz", "headline_en", "avatar"]}),
        ("About", {"fields": ["bio_uz", "bio_en", "location_uz", "location_en"]}),
        (
            "Contact and links",
            {
                "fields": [
                    "public_email",
                    "telegram_username",
                    "github_url",
                    "linkedin_url",
                    "youtube_url",
                ]
            },
        ),
        ("CV (PDF)", {"fields": ["resume_uz", "resume_en"]}),
    ]

    def has_add_permission(self, request):
        return not Profile.objects.exists()  # singleton: ikkinchi yozuv qo'shilmaydi

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ["organization", "kind", "title_en", "start", "end", "order", "is_published"]
    list_editable = ["order", "is_published"]
    list_filter = ["kind", "is_published"]


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["name_en", "slug", "category", "order", "is_published"]
    list_editable = ["order", "is_published"]
    list_filter = ["category", "is_published"]
    search_fields = ["name_uz", "name_en", "slug"]
    prepopulated_fields = {"slug": ["name_en"]}


class CoverImageFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        covers = sum(
            1
            for form in self.forms
            if form.cleaned_data
            and not form.cleaned_data.get("DELETE")
            and form.cleaned_data.get("is_cover")
        )
        if covers > 1:
            raise forms.ValidationError("A project can have only one cover image.")


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    formset = CoverImageFormSet
    extra = 0
    fields = ["image", "alt_uz", "alt_en", "order", "is_cover"]


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = [
        "title_en",
        "slug",
        "status",
        "is_main",
        "is_published",
        "case_study_reviewed",
        "order",
    ]
    list_editable = ["order", "is_published"]
    list_filter = ["is_published", "is_main", "status", "case_study_reviewed"]
    search_fields = ["title_uz", "title_en", "slug"]
    prepopulated_fields = {"slug": ["title_en"]}
    filter_horizontal = ["skills"]
    inlines = [ProjectImageInline]
    fieldsets = [
        ("Visibility", {"fields": ["is_published", "is_main", "order"]}),
        ("Basics", {"fields": ["slug", "title_uz", "title_en", "year", "status", "skills"]}),
        ("Text", {"fields": ["summary_uz", "summary_en", "role_uz", "role_en"]}),
        (
            "Long description",
            {"classes": ["collapse"], "fields": ["description_uz", "description_en"]},
        ),
        ("Links", {"fields": ["live_url", "source_url", "docs_url"]}),
        (
            "Case study",
            {
                "description": "Case study matni 'reviewed' belgilanmaguncha saytda ko'rinmaydi.",
                "fields": [
                    "case_study_reviewed",
                    "architecture",
                    "data_flow_uz",
                    "data_flow_en",
                    "challenge_uz",
                    "challenge_en",
                    "solution_uz",
                    "solution_en",
                ],
            },
        ),
    ]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # To'sib qo'ymaydi, faqat ogohlantiradi
        if obj.is_published and obj.is_main and not obj.case_study_complete:
            messages.warning(
                request,
                f"'{obj.title_en}' is a main project but its case study is incomplete "
                "(architecture, data flow, challenge, solution in both languages).",
            )
        if obj.case_study_reviewed and not obj.has_case_study_content:
            messages.warning(request, "Case study is marked reviewed but has no content.")

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        project = form.instance
        if project.is_published and not project.images.filter(is_cover=True).exists():
            messages.warning(request, f"'{project.title_en}' is published without a cover image.")
