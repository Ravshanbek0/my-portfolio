from datetime import date

import pytest
from django.db.backends.base.base import BaseDatabaseWrapper

from apps.portfolio.models import Experience, Profile, ProjectImage

from .conftest import image_file, make_project, make_skill

pytestmark = pytest.mark.django_db

ARCHITECTURE = {
    "nodes": [
        {"id": "api", "kind": "api", "x": 0, "y": 0, "label": {"uz": "API", "en": "API"}},
        {"id": "db", "kind": "db", "x": 1, "y": 0, "label": {"uz": "Baza", "en": "DB"}},
    ],
    "edges": [{"from": "api", "to": "db", "bidirectional": True}],
}


def results(response):
    assert response.status_code == 200
    return response.json()


def test_list_hides_unpublished(api):
    make_project("visible")
    make_project("draft", is_published=False)
    slugs = [p["slug"] for p in results(api.get("/api/v1/projects/"))]
    assert slugs == ["visible"]


def test_detail_unpublished_is_404_not_403(api):
    make_project("draft", is_published=False)
    response = api.get("/api/v1/projects/draft/")
    assert response.status_code == 404
    assert api.get("/api/v1/projects/does-not-exist/").status_code == 404


def test_nested_unpublished_skills_are_hidden(api):
    project = make_project("p")
    project.skills.add(make_skill("python"), make_skill("secret", is_published=False))
    listing = results(api.get("/api/v1/projects/"))[0]
    detail = results(api.get("/api/v1/projects/p/"))
    assert listing["skills"] == ["python"]
    assert detail["skills"] == ["python"]
    assert [s["id"] for s in results(api.get("/api/v1/skills/"))] == ["python"]


def test_images_only_through_published_projects(api):
    visible = make_project("visible")
    hidden = make_project("hidden", is_published=False)
    for project in (visible, hidden):
        ProjectImage.objects.create(
            project=project, image=image_file(), alt_uz="uz", alt_en="en", is_cover=True
        )
    detail = results(api.get("/api/v1/projects/visible/"))
    assert len(detail["images"]) == 1
    image = detail["images"][0]
    assert image["url"].startswith("http://testserver/media/projects/")
    assert (image["width"], image["height"], image["is_cover"]) == (40, 30, True)
    assert image["alt"] == {"uz": "uz", "en": "en"}
    assert api.get("/api/v1/projects/hidden/").status_code == 404


def test_list_query_count_is_constant(api, django_assert_max_num_queries):
    skill = make_skill("python")
    for i in range(6):
        project = make_project(f"p{i}")
        project.skills.add(skill)
        ProjectImage.objects.create(project=project, image=image_file(), alt_uz="a", alt_en="a")
    with django_assert_max_num_queries(4):
        assert len(results(api.get("/api/v1/projects/"))) == 6


def test_unknown_status_and_links_are_null(api):
    make_project("p", live_url="https://example.com/", year=2026)
    item = results(api.get("/api/v1/projects/p/"))
    assert item["status"] is None
    assert item["links"] == {"live": "https://example.com/", "source": None, "docs": None}
    assert item["year"] == 2026


def test_status_is_exposed_when_set(api):
    make_project("p", status="live")
    assert results(api.get("/api/v1/projects/p/"))["status"] == "live"


def test_case_study_is_null_until_reviewed(api):
    make_project(
        "p",
        is_main=True,
        architecture=ARCHITECTURE,
        data_flow_uz="Birinchi\n\nIkkinchi",
        data_flow_en="First\nSecond",
        challenge_uz="Muammo",
        challenge_en="Challenge",
        solution_uz="Yechim",
        solution_en="Solution",
    )
    assert results(api.get("/api/v1/projects/p/"))["case_study"] is None

    from apps.portfolio.models import Project

    Project.objects.filter(slug="p").update(case_study_reviewed=True)
    case_study = results(api.get("/api/v1/projects/p/"))["case_study"]
    assert case_study["reviewed"] is True
    assert case_study["architecture"] == ARCHITECTURE
    assert case_study["data_flow"] == {"uz": ["Birinchi", "Ikkinchi"], "en": ["First", "Second"]}
    assert case_study["challenge"] == {"uz": "Muammo", "en": "Challenge"}
    assert case_study["solution"] == {"uz": "Yechim", "en": "Solution"}


def test_reviewed_but_empty_case_study_is_null(api):
    make_project("p", case_study_reviewed=True)
    assert results(api.get("/api/v1/projects/p/"))["case_study"] is None


def test_list_never_contains_case_study(api):
    make_project("p", case_study_reviewed=True, challenge_en="x")
    assert "case_study" not in results(api.get("/api/v1/projects/"))[0]


def test_profile_404_then_ok(api):
    assert api.get("/api/v1/profile/").status_code == 404
    Profile.objects.create(
        full_name="Test Person",
        headline_uz="Salom",
        headline_en="Hello",
        location_uz="Fargʻona",
        location_en="Fergana",
        telegram_username="@some_user",
    )
    profile = results(api.get("/api/v1/profile/"))
    assert profile["full_name"] == "Test Person"
    assert profile["headline"] == {"uz": "Salom", "en": "Hello"}
    assert profile["location"]["uz"] == "Fargʻona"
    assert profile["telegram_username"] == "some_user"  # @ olib tashlangan
    assert profile["avatar"] is None
    assert profile["resume"] == {"uz": None, "en": None}


def test_experience_dates_are_year_month(api):
    Experience.objects.create(
        organization="A", start=date(2026, 5, 1), end=None, projects=["X"], order=2
    )
    Experience.objects.create(
        organization="B", kind="education", end=date(2024, 3, 1), order=1, title_uz="Kurs"
    )
    Experience.objects.create(organization="C", is_published=False)
    items = results(api.get("/api/v1/experience/"))
    assert [i["organization"] for i in items] == ["B", "A"]
    assert items[0]["start"] is None and items[0]["end"] == "2024-03"
    assert items[1]["start"] == "2026-05" and items[1]["end"] is None
    assert items[1]["projects"] == ["X"]


def test_public_get_is_cached_but_errors_and_health_are_not(api):
    make_project("p")
    ok = api.get("/api/v1/projects/")
    assert "public" in ok["Cache-Control"] and "max-age=300" in ok["Cache-Control"]
    missing = api.get("/api/v1/projects/nope/")
    assert "max-age" not in missing.get("Cache-Control", "")
    health = api.get("/api/v1/health/")
    assert "max-age=0" in health["Cache-Control"] or "no-cache" in health["Cache-Control"]


def test_health_ok_and_reports_db_failure(api, monkeypatch):
    assert results(api.get("/api/v1/health/")) == {"status": "ok"}

    def boom(*args, **kwargs):
        raise RuntimeError("db password=secret")

    monkeypatch.setattr(BaseDatabaseWrapper, "cursor", boom)
    response = api.get("/api/v1/health/")
    assert response.status_code == 503
    assert response.json() == {"status": "error"}  # tafsilot sizdirilmaydi


def test_read_endpoints_reject_writes(api):
    for url in ("/api/v1/projects/", "/api/v1/skills/", "/api/v1/profile/", "/api/v1/experience/"):
        for method in ("post", "put", "patch", "delete"):
            assert getattr(api, method)(url, {}, format="json").status_code == 405


@pytest.mark.parametrize(
    "path",
    [
        "/api/auth/login/",
        "/api/auth/registration/",
        "/api/v1/auth/login/",
        "/api/v1/register/",
        "/api/v1/users/",
        "/api/token/",
        "/api/token/refresh/",
        "/admin/",
        "/admin/login/",
    ],
)
def test_no_auth_registration_or_default_admin_routes(api, path):
    assert api.get(path).status_code == 404
    assert api.post(path, {}, format="json").status_code == 404


def test_api_never_sets_cookies_or_needs_csrf(api):
    make_project("p")
    response = api.get("/api/v1/projects/")
    assert not response.cookies
    assert "Vary" in response  # CORS (Origin) uchun


def test_cors_allows_only_configured_origin(api):
    make_project("p")
    allowed = api.get("/api/v1/projects/", HTTP_ORIGIN="https://portfolio.example")
    assert allowed["Access-Control-Allow-Origin"] == "https://portfolio.example"
    assert "Access-Control-Allow-Credentials" not in allowed
    denied = api.get("/api/v1/projects/", HTTP_ORIGIN="https://evil.example")
    assert "Access-Control-Allow-Origin" not in denied
    preflight = api.options(
        "/api/v1/contact/",
        HTTP_ORIGIN="https://portfolio.example",
        HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type",
    )
    assert preflight["Access-Control-Allow-Origin"] == "https://portfolio.example"
    assert set(preflight["Access-Control-Allow-Methods"].split(", ")) == {"GET", "POST", "OPTIONS"}
    assert set(preflight["Access-Control-Allow-Headers"].split(", ")) == {"accept", "content-type"}


def test_read_throttle(api, settings):
    settings.READ_THROTTLE_RATE = "3/min"
    codes = [api.get("/api/v1/skills/").status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]
