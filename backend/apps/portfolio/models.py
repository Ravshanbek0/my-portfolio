"""Portfolio modellari (docs/phase-1-design.md, 4-bo'lim). Matnlar uz/en alohida ustunlarda."""

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.common.fields import HttpUrlField
from apps.common.images import clean_uploaded_image, validate_image_upload
from apps.common.validators import (
    telegram_username_validator,
    validate_architecture,
    validate_pdf_upload,
    validate_project_names,
)

from .uploads import avatar_path, project_image_path, resume_path


class PublishedQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)


class Profile(models.Model):
    """Singleton: bazada faqat bitta yozuv (id=1)."""

    full_name = models.CharField(max_length=100)
    headline_uz = models.CharField(max_length=200, blank=True)
    headline_en = models.CharField(max_length=200, blank=True)
    bio_uz = models.TextField(blank=True)
    bio_en = models.TextField(blank=True)
    location_uz = models.CharField(max_length=100, blank=True)
    location_en = models.CharField(max_length=100, blank=True)
    public_email = models.EmailField(
        blank=True, help_text="Ixtiyoriy. Bo'sh = saytda ko'rsatilmaydi."
    )
    telegram_username = models.CharField(
        max_length=32,
        blank=True,
        validators=[telegram_username_validator],
        help_text="@ belgisiz.",
    )
    github_url = HttpUrlField(blank=True)
    linkedin_url = HttpUrlField(blank=True)
    youtube_url = HttpUrlField(blank=True)
    avatar = models.ImageField(
        upload_to=avatar_path, blank=True, validators=[validate_image_upload]
    )
    resume_uz = models.FileField(
        upload_to=resume_path, blank=True, validators=[validate_pdf_upload]
    )
    resume_en = models.FileField(
        upload_to=resume_path, blank=True, validators=[validate_pdf_upload]
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name="profile_singleton")]

    def __str__(self) -> str:
        return self.full_name

    def save(self, *args, **kwargs):
        self.pk = 1
        self.telegram_username = self.telegram_username.lstrip("@")
        clean_uploaded_image(self.avatar)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Profile cannot be deleted.")

    @classmethod
    def load(cls):
        return cls.objects.filter(pk=1).first()


class Experience(models.Model):
    class Kind(models.TextChoices):
        WORK = "work", "Work / internship"
        EDUCATION = "education", "Education"

    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.WORK)
    organization = models.CharField(max_length=150, help_text="Kompaniya, jamoa yoki o'quv markaz.")
    title_uz = models.CharField(max_length=150, blank=True, help_text="Lavozim yoki kurs nomi.")
    title_en = models.CharField(max_length=150, blank=True)
    note_uz = models.CharField(max_length=400, blank=True, help_text="1-2 gap.")
    note_en = models.CharField(max_length=400, blank=True)
    projects = models.JSONField(
        default=list,
        blank=True,
        validators=[validate_project_names],
        help_text='Loyiha nomlari ro\'yxati, masalan ["Kitchen", "ChatPlace"].',
    )
    start = models.DateField(null=True, blank=True, help_text="Oy aniqligida (kun muhim emas).")
    end = models.DateField(null=True, blank=True, help_text="Bo'sh = hozirgacha (work uchun).")
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        ordering = ["order", "id"]

    def __str__(self) -> str:
        return f"{self.organization} ({self.kind})"

    def clean(self):
        if self.start and self.end and self.end < self.start:
            raise ValidationError({"end": "End date cannot be before the start date."})


class Skill(models.Model):
    class Category(models.TextChoices):
        BACKEND = "backend", "Backend"
        DATABASE = "database", "Database"
        DEVOPS = "devops", "DevOps"
        FRONTEND = "frontend", "Frontend"
        AI = "ai", "AI tools"
        OTHER = "other", "Other"

    slug = models.SlugField(max_length=50, unique=True, help_text="API'da `id` sifatida chiqadi.")
    name_uz = models.CharField(max_length=100)
    name_en = models.CharField(max_length=100)
    note_uz = models.CharField(max_length=200, blank=True)
    note_en = models.CharField(max_length=200, blank=True)
    category = models.CharField(max_length=10, choices=Category.choices, default=Category.OTHER)
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        ordering = ["order", "id"]

    def __str__(self) -> str:
        return self.name_en


class Project(models.Model):
    class Status(models.TextChoices):
        LIVE = "live", "Live"
        IN_DEVELOPMENT = "in_development", "In development"
        ARCHIVED = "archived", "Archived"

    slug = models.SlugField(max_length=60, unique=True)
    title_uz = models.CharField(max_length=150)
    title_en = models.CharField(max_length=150)
    summary_uz = models.CharField(max_length=300, blank=True)
    summary_en = models.CharField(max_length=300, blank=True)
    description_uz = models.TextField(blank=True, help_text="Markdown.")
    description_en = models.TextField(blank=True, help_text="Markdown.")
    role_uz = models.CharField(max_length=150, blank=True)
    role_en = models.CharField(max_length=150, blank=True)
    year = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(2000), MaxValueValidator(2100)],
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        blank=True,
        default="",
        help_text="Loyiha holati. Bo'sh = noma'lum (saytda ko'rsatilmaydi).",
    )
    is_main = models.BooleanField(default=False, help_text="Case study bor asosiy loyiha.")
    is_published = models.BooleanField(
        default=False, help_text="Faqat e'lon qilinganlar API'da ko'rinadi."
    )
    skills = models.ManyToManyField(Skill, blank=True, related_name="projects")
    order = models.PositiveIntegerField(default=0)
    live_url = HttpUrlField(blank=True, max_length=300)
    source_url = HttpUrlField(blank=True, max_length=300)
    docs_url = HttpUrlField(blank=True, max_length=300)

    # Case study
    case_study_reviewed = models.BooleanField(
        default=False,
        help_text="Egasi case study matnini tasdiqlamaguncha u API'da ko'rinmaydi (null qaytadi).",
    )
    architecture = models.JSONField(
        default=dict,
        blank=True,
        validators=[validate_architecture],
        help_text='{"nodes": [{id, kind, x, y, label{uz,en}}], "edges": [{from, to, label?, bidirectional?}]}',
    )
    data_flow_uz = models.TextField(blank=True, help_text="Har qadam yangi qatorda.")
    data_flow_en = models.TextField(blank=True, help_text="One step per line.")
    challenge_uz = models.TextField(blank=True)
    challenge_en = models.TextField(blank=True)
    solution_uz = models.TextField(blank=True)
    solution_en = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        ordering = ["order", "id"]
        indexes = [models.Index(fields=["is_published", "order"], name="project_pub_order_idx")]

    def __str__(self) -> str:
        return self.title_en

    @property
    def has_case_study_content(self) -> bool:
        return bool(
            (self.architecture or {}).get("nodes")
            or self.data_flow_uz.strip()
            or self.data_flow_en.strip()
            or self.challenge_uz.strip()
            or self.challenge_en.strip()
            or self.solution_uz.strip()
            or self.solution_en.strip()
        )

    @property
    def case_study_complete(self) -> bool:
        """Asosiy loyiha uchun barcha bo'limlar ikkala tilda to'ldirilganmi."""
        return bool(
            (self.architecture or {}).get("nodes")
            and self.data_flow_uz.strip()
            and self.data_flow_en.strip()
            and self.challenge_uz.strip()
            and self.challenge_en.strip()
            and self.solution_uz.strip()
            and self.solution_en.strip()
        )


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(
        upload_to=project_image_path,
        width_field="width",
        height_field="height",
        validators=[validate_image_upload],
        help_text="JPEG, PNG yoki WebP, 5 MB gacha, tomoni 6000 px gacha. Tavsiya: 1600x1000.",
    )
    width = models.PositiveIntegerField(editable=False, default=0)
    height = models.PositiveIntegerField(editable=False, default=0)
    alt_uz = models.CharField(max_length=200)
    alt_en = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)
    is_cover = models.BooleanField(default=False)

    class Meta:
        ordering = ["-is_cover", "order", "id"]
        constraints = [
            # Loyihada ko'pi bilan bitta cover: buni bazaning o'zi kafolatlaydi
            models.UniqueConstraint(
                fields=["project"],
                condition=models.Q(is_cover=True),
                name="projectimage_one_cover_per_project",
            )
        ]

    def __str__(self) -> str:
        return f"{self.project.slug}: {self.alt_en}"

    def save(self, *args, **kwargs):
        clean_uploaded_image(self.image)  # EXIF'ni olib tashlab qayta kodlaydi
        super().save(*args, **kwargs)
