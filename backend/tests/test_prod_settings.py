"""Production sozlamalarini HAQIQIY `config.settings.prod` bilan, alohida jarayonda tekshiradi."""

import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
GOOD_ENV = {
    "DJANGO_SETTINGS_MODULE": "config.settings.prod",
    "SECRET_KEY": "k7#Vq9!mZ2$wX5&tR8*uB1@nC4^dF6%hJ3(gL0)pS-eY_aQ+zN=oM",
    "ADMIN_URL": "x7q-private-panel",
    "ALLOWED_HOSTS": "api.example.com",
    "CORS_ALLOWED_ORIGINS": "https://portfolio.example",
    "DATABASE_URL": "sqlite:///:memory:",
}


def run(args, env_overrides=None, remove=()):
    env = {
        k: v
        for k, v in os.environ.items()
        if k in {"PATH", "SYSTEMROOT", "TEMP", "TMP", "HOME", "USERPROFILE"}
    }
    env.update(GOOD_ENV)
    env.update(env_overrides or {})
    for key in remove:
        env.pop(key, None)
    return subprocess.run(  # noqa: S603
        [sys.executable, *args],
        cwd=BACKEND,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


def test_check_deploy_is_clean():
    result = run(["manage.py", "check", "--deploy", "--fail-level", "WARNING"])
    assert result.returncode == 0, result.stdout + result.stderr
    assert "no issues" in result.stdout


@pytest.mark.parametrize("missing", ["SECRET_KEY", "ADMIN_URL", "ALLOWED_HOSTS", "DATABASE_URL"])
def test_app_refuses_to_start_without_required_setting(missing):
    result = run(["manage.py", "check"], remove=[missing])
    assert result.returncode != 0
    assert "ImproperlyConfigured" in result.stderr


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"SECRET_KEY": "dev-short"}, "SECRET_KEY"),
        ({"SECRET_KEY": "short"}, "SECRET_KEY"),
        ({"ADMIN_URL": "admin"}, "ADMIN_URL"),
        ({"ADMIN_URL": "/Admin/"}, "ADMIN_URL"),
    ],
)
def test_weak_or_default_values_are_rejected(override, message):
    result = run(["manage.py", "check"], override)
    assert result.returncode != 0 and message in result.stderr


PROBE = textwrap.dedent(
    """
    import json, django
    django.setup()
    from django.conf import settings
    from django.core.management import call_command
    from django.test import Client

    call_command("createcachetable", verbosity=0)  # prod kesh: DatabaseCache jadvali kerak
    c = Client()
    https = {"HTTP_HOST": "api.example.com", "HTTP_X_FORWARDED_PROTO": "https"}
    out = {"debug": settings.DEBUG}

    r = c.get("/api/v1/health/", **https)
    out["health"] = r.status_code
    out["headers"] = {k: r[k] for k in (
        "Strict-Transport-Security", "X-Content-Type-Options", "X-Frame-Options",
        "Referrer-Policy", "Content-Security-Policy", "Cross-Origin-Opener-Policy") if k in r}

    out["http_redirect"] = c.get("/api/schema/", HTTP_HOST="api.example.com").status_code
    out["http_health"] = c.get("/api/v1/health/", HTTP_HOST="api.example.com").status_code
    out["bad_host"] = c.get("/api/v1/health/", HTTP_HOST="evil.example", HTTP_X_FORWARDED_PROTO="https").status_code
    out["admin_default"] = c.get("/admin/", **https).status_code
    out["admin_custom"] = c.get("/x7q-private-panel/login/", **https).status_code
    out["admin_cookie_flags"] = None
    login = c.get("/x7q-private-panel/login/", **https)
    cookie = login.cookies.get("csrftoken")
    out["csrf_cookie"] = {"secure": bool(cookie["secure"]), "httponly": bool(cookie["httponly"]), "samesite": cookie["samesite"]} if cookie else None

    ok = c.get("/api/schema/", HTTP_ORIGIN="https://portfolio.example", **https)
    bad = c.get("/api/schema/", HTTP_ORIGIN="https://evil.example", **https)
    out["cors_ok"] = ok.get("Access-Control-Allow-Origin")
    out["cors_bad"] = bad.get("Access-Control-Allow-Origin")
    out["cors_credentials"] = ok.get("Access-Control-Allow-Credentials")
    out["static_storage"] = settings.STORAGES["staticfiles"]["BACKEND"]
    print("PROBE" + json.dumps(out))
    """
)


def test_production_http_behaviour():
    result = run(["-c", PROBE])
    assert result.returncode == 0, result.stdout + result.stderr
    out = json.loads(result.stdout.split("PROBE", 1)[1])

    assert out["debug"] is False
    assert out["health"] == 200
    headers = out["headers"]
    assert "max-age=31536000" in headers["Strict-Transport-Security"]
    assert "includeSubDomains" in headers["Strict-Transport-Security"]
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["X-Frame-Options"] == "DENY"
    assert headers["Referrer-Policy"] == "same-origin"
    assert "default-src 'self'" in headers["Content-Security-Policy"]
    assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]
    assert headers["Cross-Origin-Opener-Policy"] == "same-origin"

    assert out["http_redirect"] == 301  # http -> https
    assert out["http_health"] == 200  # Docker healthcheck http bilan keladi
    assert out["bad_host"] == 400  # ALLOWED_HOSTS
    assert out["admin_default"] == 404
    assert out["admin_custom"] == 200
    assert out["csrf_cookie"] == {"secure": True, "httponly": True, "samesite": "Lax"}

    assert out["cors_ok"] == "https://portfolio.example"
    assert out["cors_bad"] is None
    assert out["cors_credentials"] is None
