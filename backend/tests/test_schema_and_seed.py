import json
from pathlib import Path

import pytest
from django.core.management import call_command

from apps.portfolio.models import Experience, Profile, Project, Skill

from .conftest import make_project

pytestmark = pytest.mark.django_db

SNAPSHOT = Path(__file__).resolve().parents[2] / "frontend" / "src" / "data" / "snapshot.json"


# --- OpenAPI ------------------------------------------------------------------------------------


def test_schema_generates_without_warnings(tmp_path):
    out = tmp_path / "schema.json"
    call_command("spectacular", "--fail-on-warn", "--format", "openapi-json", "--file", str(out))
    schema = json.loads(out.read_text(encoding="utf-8"))
    assert schema["openapi"].startswith("3.")
    assert set(schema["paths"]) == {
        "/api/v1/health/",
        "/api/v1/profile/",
        "/api/v1/experience/",
        "/api/v1/skills/",
        "/api/v1/projects/",
        "/api/v1/projects/{slug}/",
        "/api/v1/contact/",
    }
    assert "security" not in schema and "securitySchemes" not in schema.get("components", {})
    edge = schema["components"]["schemas"]["DiagramEdge"]
    assert "from" in edge["properties"] and "to" in edge["properties"]
    contact_responses = schema["paths"]["/api/v1/contact/"]["post"]["responses"]
    assert {"201", "400", "429"} <= set(contact_responses)


def test_schema_and_swagger_ui_endpoints(client):
    schema = client.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
    assert schema.status_code == 200
    page = client.get("/api/docs/")
    assert page.status_code == 200
    html = page.content.decode()
    assert "/static/drf_spectacular_sidecar/swagger-ui-dist/swagger-ui-bundle.js" in html
    assert "cdn" not in html.lower()  # fayllar o'zimizdan
    csp = page["Content-Security-Policy"]
    assert "script-src 'self'" in csp  # inline skript uchun istisno YO'Q
    assert "'unsafe-inline'" not in csp.split("script-src")[1].split(";")[0]
    # Skript alohida URL'dan, content-type JavaScript
    script = client.get("/api/docs/?script=")
    assert script.status_code == 200 and "javascript" in script["Content-Type"]


# --- seed ---------------------------------------------------------------------------------------


@pytest.fixture
def snapshot():
    if not SNAPSHOT.exists():
        pytest.skip("frontend snapshot.json topilmadi")
    return json.loads(SNAPSHOT.read_text(encoding="utf-8"))


def test_seed_loads_content_and_is_idempotent(capsys):
    call_command("seed_portfolio")
    counts = (
        Profile.objects.count(),
        Experience.objects.count(),
        Skill.objects.count(),
        Project.objects.count(),
    )
    assert counts[0] == 1 and counts[1:] == (5, 21, 8)
    call_command("seed_portfolio")
    assert (
        Profile.objects.count(),
        Experience.objects.count(),
        Skill.objects.count(),
        Project.objects.count(),
    ) == counts


def test_seed_exposes_ai_tools_and_youtube_channel(api):
    call_command("seed_portfolio")
    assert (
        api.get("/api/v1/profile/").json()["youtube_url"]
        == "https://www.youtube.com/@ToonVibeMusic/"
    )

    skills = {s["id"]: s for s in api.get("/api/v1/skills/").json()}
    ai = {sid for sid, s in skills.items() if s["category"] == "ai"}
    assert {"fal-ai", "capcut", "inshot", "flow"} <= ai
    assert "python" not in ai

    # Loyihaga bog'langan AI vositalari youtube-automation kodida topilgan: fal.ai, OpenAI, Gemini, ElevenLabs
    project = api.get("/api/v1/projects/youtube-automation/").json()
    assert {"fal-ai", "chatgpt", "gemini", "elevenlabs"} <= set(project["skills"])
    assert project["links"]["live"] == "https://ytstudio.uz/"


def test_seed_links_chatplace_and_ultimate_xi_firebase(api):
    call_command("seed_portfolio")
    chatplace = api.get("/api/v1/projects/chatplace/").json()
    assert chatplace["links"]["live"] == "https://chatplace-fgsy.onrender.com"

    # Egasi aytdi va kodda tasdiqlandi: onlayn 1v1 xonalar Firebase Realtime Database'da (`firebase/database`).
    ultimate = api.get("/api/v1/projects/ultimate-xi-draft/").json()
    assert "firebase" in ultimate["skills"]
    assert ultimate["links"]["live"] == "https://ultimate-team-nine.vercel.app/"
    assert "Firebase Realtime Database" in ultimate["summary"]["uz"]
    assert "Firebase Realtime Database" in ultimate["summary"]["en"]
    firebase = next(s for s in api.get("/api/v1/skills/").json() if s["id"] == "firebase")
    assert firebase["category"] == "database"


def test_every_project_without_live_link_has_an_explanation_page(api):
    """Saytda rasm bosilganda jonli sayt yoki tushuntirish sahifasi ochiladi: ikkalasi ham yo'q loyiha bo'lmasin."""
    call_command("seed_portfolio")
    for item in api.get("/api/v1/projects/").json():
        detail = api.get(f"/api/v1/projects/{item['slug']}/").json()
        if item["links"]["live"]:
            continue
        assert detail["description"]["uz"].strip(), item["slug"]
        assert detail["description"]["en"].strip(), item["slug"]


def test_seed_does_not_overwrite_admin_edits_unless_update_is_given():
    call_command("seed_portfolio")
    Project.objects.filter(slug="qozon").update(title_en="Edited in admin", status="live")
    Profile.objects.filter(pk=1).update(full_name="Edited Name")
    call_command("seed_portfolio")
    assert Project.objects.get(slug="qozon").title_en == "Edited in admin"
    assert Profile.objects.get().full_name == "Edited Name"
    call_command("seed_portfolio", "--update")
    assert Project.objects.get(slug="qozon").title_en == "Qozon"
    assert Project.objects.get(slug="qozon").status == ""
    assert Profile.objects.get().full_name == "Ravshanbek Nabijonov"


def test_seeded_case_studies_are_public_only_when_reviewed(api, capsys):
    call_command("seed_portfolio")
    mains = Project.objects.filter(is_main=True).order_by("order").values_list("slug", flat=True)
    assert list(mains) == ["youtube-automation", "qozon", "mycloud"]

    # Egasi uchala asosiy loyihaning case study'sini tasdiqladi (2026-12-27): API'da ko'rinadi
    for slug in ("youtube-automation", "qozon", "mycloud"):
        project = Project.objects.get(slug=slug)
        assert project.case_study_reviewed is True
        case = api.get(f"/api/v1/projects/{slug}/").json()["case_study"]
        assert case["reviewed"] is True
        assert case["architecture"]["nodes"]

    # Barber asosiy emas, saytda ko'rsatilmaydi: qoralamasi saqlangan, lekin API'ga chiqmaydi
    barber = Project.objects.get(slug="barber")
    assert barber.is_main is False
    assert barber.has_case_study_content
    assert barber.case_study_reviewed is False
    assert api.get("/api/v1/projects/barber/").json()["case_study"] is None

    # Tasdiqni admin'da olib tashlasa, case study yana yashirinadi
    Project.objects.filter(slug="qozon").update(case_study_reviewed=False)
    assert api.get("/api/v1/projects/qozon/").json()["case_study"] is None

    # check_content: tasdiqlanmagan asosiy loyiha qolmadi; matni to'liq
    capsys.readouterr()
    Project.objects.filter(slug="qozon").update(case_study_reviewed=True)
    call_command("check_content")
    out = capsys.readouterr().out
    assert "hali 'reviewed' emas" not in out
    assert "case study to'liq emas" not in out


def test_api_output_matches_frontend_snapshot_contract(api, snapshot):
    """API javobi frontend `snapshot.json` (types.ts) bilan bir xil shaklda va qiymatda."""
    call_command("seed_portfolio")

    profile = api.get("/api/v1/profile/").json()
    for key, value in snapshot["profile"].items():
        assert profile[key] == value, key

    experience = api.get("/api/v1/experience/").json()
    assert experience == snapshot["experience"]

    skills = api.get("/api/v1/skills/").json()
    assert skills == snapshot["skills"]

    projects = {p["slug"]: p for p in api.get("/api/v1/projects/").json()}
    assert list(projects) == [
        p["slug"] for p in sorted(snapshot["projects"], key=lambda p: p["order"])
    ]
    for expected in snapshot["projects"]:
        actual = projects[expected["slug"]]
        for key in (
            "title",
            "summary",
            "role",
            "year",
            "status",
            "is_main",
            "order",
            "skills",
            "links",
        ):
            assert actual[key] == expected[key], (expected["slug"], key)
        assert actual["images"] == []
        # Batafsil tushuntirish faqat detail javobida bo'ladi
        detail = api.get(f"/api/v1/projects/{expected['slug']}/").json()
        assert detail["description"] == expected["description"], expected["slug"]


def test_seed_with_unknown_skill_fails_atomically(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(
        json.dumps(
            {
                "skills": [
                    {"id": "python", "name": {}, "note": {}, "category": "backend", "order": 1}
                ],
                "projects": [
                    {"slug": "p", "title": {"uz": "a", "en": "a"}, "skills": ["ghost"], "links": {}}
                ],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(Exception, match="noma'lum skill"):
        call_command("seed_portfolio", "--file", str(bad))
    assert Skill.objects.count() == 0 and Project.objects.count() == 0  # hech narsa yarim qolmaydi


def test_seed_missing_file_is_clear_error(tmp_path):
    with pytest.raises(Exception, match="o'qib bo'lmadi"):
        call_command("seed_portfolio", "--file", str(tmp_path / "nope.json"))


def test_check_content_is_clean_for_complete_project(capsys):
    from apps.portfolio.models import ProjectImage

    from .conftest import image_file

    Profile.objects.create(full_name="X")
    project = make_project(
        "p",
        is_main=True,
        case_study_reviewed=True,
        architecture={
            "nodes": [{"id": "a", "kind": "api", "x": 0, "y": 0, "label": {"uz": "A", "en": "A"}}],
            "edges": [],
        },
        data_flow_uz="bir",
        data_flow_en="one",
        challenge_uz="m",
        challenge_en="c",
        solution_uz="y",
        solution_en="s",
    )
    ProjectImage.objects.create(
        project=project, image=image_file(), alt_uz="a", alt_en="a", is_cover=True
    )
    call_command("check_content", "--strict")
    assert "Hammasi joyida" in capsys.readouterr().out
