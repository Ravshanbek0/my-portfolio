import io
import uuid
from datetime import date

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from PIL import Image

from apps.common.images import MAX_IMAGE_BYTES, validate_image_upload
from apps.common.validators import validate_architecture, validate_pdf_upload
from apps.portfolio.models import Experience, Profile, Project, ProjectImage

from .conftest import image_file, make_project

pytestmark = pytest.mark.django_db


# --- rasm tekshiruvi ----------------------------------------------------------------------------


@pytest.mark.parametrize("fmt", ["PNG", "JPEG", "WEBP"])
def test_valid_images_pass(fmt):
    validate_image_upload(image_file(fmt))


def test_svg_is_rejected_even_with_image_extension():
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
    for name in ("logo.svg", "logo.png", "logo.jpg"):
        with pytest.raises(ValidationError) as info:
            validate_image_upload(SimpleUploadedFile(name, svg, content_type="image/png"))
        assert info.value.code == "invalid_image"


def test_non_image_with_image_name_is_rejected():
    with pytest.raises(ValidationError):
        validate_image_upload(
            SimpleUploadedFile("a.png", b"<?php echo 1; ?>", content_type="image/png")
        )


def test_other_real_formats_are_rejected():
    for fmt, name in (("GIF", "a.gif"), ("BMP", "a.bmp"), ("TIFF", "a.tiff")):
        buffer = io.BytesIO()
        Image.new("RGB", (10, 10)).save(buffer, format=fmt)
        with pytest.raises(ValidationError) as info:
            validate_image_upload(SimpleUploadedFile(name, buffer.getvalue()))
        assert info.value.code == "invalid_image_format"


def test_extension_is_not_trusted_png_named_exe_is_still_a_valid_png():
    validate_image_upload(SimpleUploadedFile("evil.exe", image_file("PNG").read()))


def test_truncated_image_is_rejected():
    data = image_file("PNG", size=(200, 200)).read()
    with pytest.raises(ValidationError):
        validate_image_upload(SimpleUploadedFile("a.png", data[: len(data) // 2]))


def test_oversized_file_is_rejected():
    big = SimpleUploadedFile("a.png", image_file("PNG").read() + b"0" * MAX_IMAGE_BYTES)
    with pytest.raises(ValidationError) as info:
        validate_image_upload(big)
    assert info.value.code == "file_too_large"


def test_too_many_pixels_per_side_is_rejected_before_decoding():
    # Juda kichik fayl (siqilgan), lekin 6001 px: dekodlashdan oldin rad etiladi
    with pytest.raises(ValidationError) as info:
        validate_image_upload(image_file("PNG", size=(6001, 4)))
    assert info.value.code == "image_dimensions"


def test_decompression_bomb_warning_is_an_error(monkeypatch):
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", 100)
    with pytest.raises(ValidationError) as info:
        validate_image_upload(image_file("PNG", size=(50, 50)))
    assert info.value.code == "invalid_image"


def test_pdf_validator():
    validate_pdf_upload(SimpleUploadedFile("cv.pdf", b"%PDF-1.7\n..."))
    with pytest.raises(ValidationError):
        validate_pdf_upload(SimpleUploadedFile("cv.pdf", b"<html>not a pdf</html>"))


# --- saqlashda tozalash -------------------------------------------------------------------------


def test_saved_image_has_no_exif_uuid_name_and_dimensions():
    project = make_project("p")
    upload = image_file("JPEG", size=(64, 48), exif=True, name="My Holiday Photo.JPG")
    assert Image.open(io.BytesIO(upload.read())).getexif().get(0x010F) == "SecretCameraMaker"
    upload.seek(0)

    image = ProjectImage.objects.create(project=project, image=upload, alt_uz="a", alt_en="a")
    image.refresh_from_db()

    name = image.image.name
    assert name.startswith("projects/") and name.endswith(".jpg")
    assert "Holiday" not in name
    uuid.UUID(name.removeprefix("projects/").removesuffix(".jpg"))  # nom UUID
    assert (image.width, image.height) == (64, 48)
    with Image.open(image.image.path) as stored:
        assert len(stored.getexif()) == 0  # EXIF (kamera, GPS) tushib qolgan
        assert stored.format == "JPEG"


@pytest.mark.parametrize(("fmt", "suffix"), [("PNG", ".png"), ("WEBP", ".webp")])
def test_saved_image_keeps_real_format(fmt, suffix):
    project = make_project("p")
    image = ProjectImage.objects.create(
        project=project, image=image_file(fmt, name="x.whatever"), alt_uz="a", alt_en="a"
    )
    assert image.image.name.endswith(suffix)


def test_resaving_existing_image_does_not_reencode():
    project = make_project("p")
    image = ProjectImage.objects.create(project=project, image=image_file(), alt_uz="a", alt_en="a")
    before = image.image.name
    image.alt_en = "changed"
    image.save()
    assert image.image.name == before


def test_model_full_clean_rejects_invalid_upload():
    project = make_project("p")
    bad = ProjectImage(
        project=project,
        image=SimpleUploadedFile("a.png", b"not an image"),
        alt_uz="a",
        alt_en="a",
    )
    with pytest.raises(ValidationError) as info:
        bad.full_clean()
    assert "image" in info.value.message_dict


# --- cheklovlar ---------------------------------------------------------------------------------


def test_only_one_cover_image_per_project_is_enforced_by_the_database():
    project = make_project("p")
    other = make_project("q")
    ProjectImage.objects.create(
        project=project, image=image_file(), alt_uz="a", alt_en="a", is_cover=True
    )
    ProjectImage.objects.create(
        project=project, image=image_file(), alt_uz="b", alt_en="b"
    )  # cover emas
    ProjectImage.objects.create(
        project=other, image=image_file(), alt_uz="c", alt_en="c", is_cover=True
    )
    with pytest.raises(IntegrityError), transaction.atomic():
        ProjectImage.objects.create(
            project=project, image=image_file(), alt_uz="d", alt_en="d", is_cover=True
        )


def test_profile_is_a_singleton():
    Profile.objects.create(full_name="One")
    with pytest.raises(IntegrityError), transaction.atomic():
        Profile.objects.create(full_name="Two")  # save() pk=1 majburlaydi
    with pytest.raises(IntegrityError), transaction.atomic():
        Profile.objects.bulk_create(
            [Profile(id=2, full_name="Two")]
        )  # save() ni aylanib o'tsa ham CHECK ushlaydi
    assert Profile.objects.count() == 1


def test_profile_cannot_be_deleted_and_strips_at_sign():
    profile = Profile.objects.create(full_name="One", telegram_username="@some_name")
    assert profile.telegram_username == "some_name"
    with pytest.raises(ValidationError):
        profile.delete()


@pytest.mark.parametrize("bad", ["ab", "has space", "with-dash", "x" * 33, "1startsdigit"])
def test_telegram_username_validation(bad):
    with pytest.raises(ValidationError):
        Profile(full_name="One", telegram_username=bad).full_clean()


@pytest.mark.parametrize(
    "url",
    ["javascript:alert(1)", "data:text/html,x", "ftp://example.com/file", "file:///etc/passwd"],
)
def test_only_http_urls_are_accepted(url):
    for field in ("live_url", "source_url", "docs_url"):
        project = Project(slug="p", title_uz="a", title_en="a", **{field: url})
        with pytest.raises(ValidationError) as info:
            project.full_clean()
        assert field in info.value.message_dict
    with pytest.raises(ValidationError):
        Profile(full_name="a", github_url=url).full_clean()


def test_https_urls_are_accepted():
    Project(slug="p", title_uz="a", title_en="a", live_url="https://example.com/x").full_clean()


def test_published_queryset_only_returns_published():
    make_project("a")
    make_project("b", is_published=False)
    assert list(Project.objects.published().values_list("slug", flat=True)) == ["a"]
    assert Project.objects.count() == 2


def test_new_projects_are_unpublished_by_default():
    project = Project.objects.create(slug="x", title_uz="a", title_en="a")
    assert project.is_published is False and project.case_study_reviewed is False


def test_experience_end_cannot_precede_start():
    with pytest.raises(ValidationError) as info:
        Experience(organization="A", start=date(2026, 5, 1), end=date(2025, 1, 1)).full_clean()
    assert "end" in info.value.message_dict


def test_experience_projects_must_be_list_of_strings():
    for bad in ("Kitchen", [1, 2], ["x" * 101], [""], ["a"] * 21):
        with pytest.raises(ValidationError):
            Experience(organization="A", projects=bad).full_clean()


# --- arxitektura validatori ---------------------------------------------------------------------


def node(node_id="a", **overrides):
    return {
        "id": node_id,
        "kind": "api",
        "x": 0,
        "y": 0,
        "label": {"uz": "A", "en": "A"},
        **overrides,
    }


def test_architecture_accepts_valid_and_empty():
    validate_architecture({})
    validate_architecture({"nodes": [], "edges": []})
    validate_architecture(
        {
            "nodes": [node("a"), node("b")],
            "edges": [{"from": "a", "to": "b", "bidirectional": True}],
        }
    )


@pytest.mark.parametrize(
    "bad",
    [
        [],
        {"nodes": "x"},
        {"extra": 1},
        {"nodes": [node("a"), node("a")]},  # takroriy id
        {"nodes": [node("a", kind="weird")]},
        {"nodes": [node("a", x=-1)]},
        {"nodes": [node("a", x=True)]},
        {"nodes": [node("a", label={"uz": "A"})]},
        {"nodes": [node("<script>")]},
        {"nodes": [{"id": "a"}]},
        {"nodes": [node("a")], "edges": [{"from": "a", "to": "ghost"}]},
        {"nodes": [node("a")], "edges": [{"from": "a", "to": "a", "bidirectional": "yes"}]},
        {"nodes": [node("a")], "edges": [{"from": "a", "to": "a", "evil": 1}]},
        {"nodes": [node(f"n{i}") for i in range(31)]},
    ],
)
def test_architecture_rejects_bad_shapes(bad):
    with pytest.raises(ValidationError):
        validate_architecture(bad)
