import logging

import pytest
import requests
from django.core.management import call_command

from apps.common.ip import get_client_ip
from apps.contact import services, telegram
from apps.contact.models import ContactMessage

from .conftest import TELEGRAM_TOKEN

pytestmark = pytest.mark.django_db

URL = "/api/v1/contact/"
VALID = {
    "name": "Ali Valiyev",
    "email": "ali@example.com",
    "message": "Salom! Loyiha haqida gaplashmoqchi edim.",
    "locale": "uz",
    "website": "",
}


class FakeResponse:
    def __init__(self, status_code=200):
        self.status_code = status_code


def post(api, payload=None, **extra):
    return api.post(URL, {**VALID, **(payload or {})}, format="json", **extra)


def error_codes(response):
    return {field: [e["code"] for e in items] for field, items in response.json()["errors"].items()}


# --- muvaffaqiyat -------------------------------------------------------------------------------


def test_valid_message_is_saved_and_acknowledged(api):
    response = post(api, HTTP_USER_AGENT="TestAgent/1.0")
    assert response.status_code == 201
    assert response.json() == {"status": "received"}
    message = ContactMessage.objects.get()
    assert (message.name, message.email, message.locale) == ("Ali Valiyev", "ali@example.com", "uz")
    assert message.user_agent == "TestAgent/1.0"
    assert message.is_read is False


def test_raw_ip_is_never_stored_only_hmac(api):
    post(api, REMOTE_ADDR="203.0.113.7", HTTP_X_FORWARDED_FOR="198.51.100.9")
    message = ContactMessage.objects.get()
    stored = " ".join(str(v) for v in vars(message).values())
    assert "198.51.100.9" not in stored and "203.0.113.7" not in stored
    assert len(message.ip_hash) == 64 and int(message.ip_hash, 16) >= 0


def test_same_ip_gets_same_hash_different_ip_differs(api, settings):
    settings.CONTACT_THROTTLE_RATES = dict.fromkeys(settings.CONTACT_THROTTLE_RATES, "100/min")
    post(api, HTTP_X_FORWARDED_FOR="198.51.100.1")
    post(api, HTTP_X_FORWARDED_FOR="198.51.100.1")
    post(api, HTTP_X_FORWARDED_FOR="198.51.100.2")
    first, second, third = ContactMessage.objects.order_by("id").values_list("ip_hash", flat=True)
    assert first == second != third


def test_locale_defaults_to_uz(api):
    payload = {k: v for k, v in VALID.items() if k != "locale"}
    assert api.post(URL, payload, format="json").status_code == 201
    assert ContactMessage.objects.get().locale == "uz"


# --- honeypot -----------------------------------------------------------------------------------


def test_honeypot_returns_201_but_stores_and_sends_nothing(api, telegram_on, monkeypatch, caplog):
    calls = []
    monkeypatch.setattr(telegram.requests, "post", lambda *a, **k: calls.append(1))
    with caplog.at_level(logging.INFO, logger="apps.contact"):
        response = post(api, {"website": "http://spam.example"})
    assert response.status_code == 201
    assert response.json() == {"status": "received"}
    assert ContactMessage.objects.count() == 0
    assert calls == []
    assert "honeypot triggered (total=1)" in caplog.text


def test_honeypot_wins_even_if_other_fields_are_invalid(api):
    response = api.post(URL, {"website": "x", "email": "not-an-email"}, format="json")
    assert response.status_code == 201
    assert ContactMessage.objects.count() == 0


# --- validatsiya --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("payload", "field", "code"),
    [
        ({"name": ""}, "name", "blank"),
        ({"name": "A"}, "name", "min_length"),
        ({"name": "x" * 101}, "name", "max_length"),
        ({"name": "\x00\x01\x02"}, "name", "min_length"),  # tozalangach bo'sh qoladi
        ({"email": "not-an-email"}, "email", "invalid"),
        ({"email": ""}, "email", "blank"),
        ({"message": "qisqa"}, "message", "min_length"),
        ({"message": "x" * 2001}, "message", "max_length"),
        ({"message": "   \x00   "}, "message", "min_length"),
        ({"locale": "ru"}, "locale", "invalid_choice"),
    ],
)
def test_invalid_input_returns_400_with_codes(api, payload, field, code):
    response = post(api, payload)
    assert response.status_code == 400
    assert code in error_codes(response)[field]
    assert ContactMessage.objects.count() == 0


def test_missing_fields_are_required(api):
    response = api.post(URL, {}, format="json")
    assert response.status_code == 400
    assert {"name", "email", "message"} <= set(error_codes(response))
    assert error_codes(response)["name"] == ["required"]
    assert set(response.json()) == {"errors"}
    assert {"code", "message"} == set(response.json()["errors"]["name"][0])


@pytest.mark.parametrize("body", [[], "just text", 123, None])
def test_non_object_body_is_400(api, body):
    assert api.post(URL, body, format="json").status_code == 400


def test_malformed_json_and_wrong_content_type(api):
    assert api.post(URL, "{not json", content_type="application/json").status_code == 400
    assert (
        api.post(URL, "name=x", content_type="application/x-www-form-urlencoded").status_code == 415
    )


def test_control_characters_are_removed_but_newlines_kept_in_message(api):
    post(
        api,
        {
            "name": "Ali\x00  \u202eValiyev\n",
            "message": "Birinchi qator\r\nIkkinchi\x07 qator\x00 \u202e tugadi!",
        },
    )
    message = ContactMessage.objects.get()
    assert message.name == "Ali Valiyev"
    assert message.message == "Birinchi qator\nIkkinchi qator  tugadi!"
    assert "\x00" not in message.message and "\u202e" not in message.message


# --- rate limit ---------------------------------------------------------------------------------


def test_per_minute_limit_returns_429_with_retry_after(api):
    codes = [post(api).status_code for _ in range(3)]
    assert codes == [201, 201, 429]
    limited = post(api)
    assert limited.status_code == 429
    assert int(limited["Retry-After"]) > 0
    assert ContactMessage.objects.count() == 2


def test_per_hour_limit(api, settings):
    settings.CONTACT_THROTTLE_RATES = {
        **settings.CONTACT_THROTTLE_RATES,
        "contact_minute": "100/min",
    }
    codes = [post(api).status_code for _ in range(6)]
    assert codes == [201] * 5 + [429]


def test_global_daily_limit_applies_across_ips(api, settings):
    settings.CONTACT_THROTTLE_RATES = {
        "contact_minute": "100/min",
        "contact_hour": "100/hour",
        "contact_day_global": "3/day",
    }
    codes = [post(api, HTTP_X_FORWARDED_FOR=f"198.51.100.{i}").status_code for i in range(1, 5)]
    assert codes == [201, 201, 201, 429]


def test_other_clients_are_not_blocked_by_one_client(api):
    assert [post(api, HTTP_X_FORWARDED_FOR="198.51.100.1").status_code for _ in range(3)] == [
        201,
        201,
        429,
    ]
    assert post(api, HTTP_X_FORWARDED_FOR="198.51.100.2").status_code == 201


# --- proxy ortida IP ----------------------------------------------------------------------------


def test_client_ip_uses_last_forwarded_entry_so_spoofing_does_not_help(api, rf, settings):
    settings.NUM_PROXIES = 1
    request = rf.get("/", HTTP_X_FORWARDED_FOR="6.6.6.6, 198.51.100.9", REMOTE_ADDR="10.0.0.2")
    assert get_client_ip(request) == "198.51.100.9"
    # Soxta sarlavhani o'zgartirish chegarani aylanib o'tkazmaydi
    codes = [
        post(api, HTTP_X_FORWARDED_FOR=f"1.1.1.{i}, 198.51.100.9").status_code for i in range(1, 4)
    ]
    assert codes == [201, 201, 429]


def test_client_ip_without_proxy_ignores_forwarded_header(rf, settings):
    settings.NUM_PROXIES = 0
    request = rf.get("/", HTTP_X_FORWARDED_FOR="6.6.6.6", REMOTE_ADDR="10.0.0.2")
    assert get_client_ip(request) == "10.0.0.2"


def test_two_proxies_take_second_from_last(rf, settings):
    settings.NUM_PROXIES = 2
    request = rf.get(
        "/", HTTP_X_FORWARDED_FOR="9.9.9.9, 198.51.100.9, 10.1.1.1", REMOTE_ADDR="10.0.0.2"
    )
    assert get_client_ip(request) == "198.51.100.9"


@pytest.mark.parametrize("header", ["garbage", "999.1.1.1", ",,,", "' OR 1=1 --"])
def test_invalid_forwarded_value_falls_back_to_remote_addr(rf, settings, header):
    settings.NUM_PROXIES = 1
    assert (
        get_client_ip(rf.get("/", HTTP_X_FORWARDED_FOR=header, REMOTE_ADDR="10.0.0.2"))
        == "10.0.0.2"
    )


# --- Telegram -----------------------------------------------------------------------------------


def test_not_configured_keeps_message_pending(api, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        assert post(api).status_code == 201
    message = ContactMessage.objects.get()
    assert message.telegram_status == "pending"
    assert message.telegram_last_error == "not_configured"
    assert message.telegram_attempts == 0


def test_successful_delivery_marks_sent(
    api, telegram_on, monkeypatch, django_capture_on_commit_callbacks
):
    sent = {}

    def fake_post(url, json, timeout):
        sent.update(url=url, json=json, timeout=timeout)
        return FakeResponse(200)

    monkeypatch.setattr(telegram.requests, "post", fake_post)
    with django_capture_on_commit_callbacks(execute=True):
        assert post(api).status_code == 201
    message = ContactMessage.objects.get()
    assert message.telegram_status == "sent"
    assert message.telegram_attempts == 1
    assert message.telegram_sent_at is not None
    assert sent["url"] == f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    assert sent["json"]["chat_id"] == "42"
    assert (
        "parse_mode" not in sent["json"]
    )  # foydalanuvchi matni HTML/Markdown sifatida talqin qilinmaydi
    assert "Ali Valiyev" in sent["json"]["text"] and "ali@example.com" in sent["json"]["text"]
    assert sent["timeout"] == 5


def test_telegram_text_is_capped_at_4096(monkeypatch, telegram_on):
    captured = {}
    monkeypatch.setattr(
        telegram.requests,
        "post",
        lambda url, json, timeout: captured.update(json) or FakeResponse(),
    )
    telegram.send_message("x" * 10_000)
    assert len(captured["text"]) == 4096


def test_telegram_network_failure_keeps_message_returns_201_and_never_leaks_token(
    api, telegram_on, monkeypatch, caplog, django_capture_on_commit_callbacks
):
    def explode(url, json, timeout):
        # haqiqiy `requests` xatolari URL (va demak token) ni matniga qo'shadi
        raise requests.ConnectionError(f"HTTPSConnectionPool: Max retries exceeded with url: {url}")

    monkeypatch.setattr(telegram.requests, "post", explode)
    with caplog.at_level(logging.DEBUG), django_capture_on_commit_callbacks(execute=True):
        response = post(api)
    assert response.status_code == 201
    message = ContactMessage.objects.get()
    assert message.telegram_status == "failed"
    assert message.telegram_attempts == 1
    assert message.telegram_last_error == "ConnectionError"
    assert TELEGRAM_TOKEN not in message.telegram_last_error
    assert TELEGRAM_TOKEN not in caplog.text
    assert "api.telegram.org" not in caplog.text


def test_telegram_http_error_status_is_recorded_without_body(
    api, telegram_on, monkeypatch, django_capture_on_commit_callbacks
):
    monkeypatch.setattr(telegram.requests, "post", lambda url, json, timeout: FakeResponse(502))
    with django_capture_on_commit_callbacks(execute=True):
        assert post(api).status_code == 201
    message = ContactMessage.objects.get()
    assert (message.telegram_status, message.telegram_last_error) == ("failed", "http_502")


def test_unexpected_bug_in_delivery_never_breaks_the_response(
    api, telegram_on, monkeypatch, django_capture_on_commit_callbacks
):
    def bug(text):
        raise RuntimeError("bug")

    monkeypatch.setattr(telegram, "send_message", bug)
    with django_capture_on_commit_callbacks(execute=True):
        assert post(api).status_code == 201
    assert ContactMessage.objects.count() == 1


def test_telegram_error_is_not_chained_to_original_exception(telegram_on, monkeypatch):
    def explode(url, json, timeout):
        raise requests.ConnectionError(f"...{url}...")

    monkeypatch.setattr(telegram.requests, "post", explode)
    with pytest.raises(telegram.TelegramError) as info:
        telegram.send_message("hi")
    assert info.value.__context__ is None and info.value.__cause__ is None
    assert TELEGRAM_TOKEN not in str(info.value)


# --- qayta urinish ------------------------------------------------------------------------------


def make_message(**kwargs):
    defaults = {"name": "Ali", "email": "a@example.com", "message": "Salom, bu sinov xabari."}
    return ContactMessage.objects.create(**{**defaults, **kwargs})


def test_retry_command_delivers_failed_and_pending(telegram_on, monkeypatch, capsys):
    failed = make_message(
        telegram_status="failed", telegram_attempts=2, telegram_last_error="Timeout"
    )
    pending = make_message()
    done = make_message(telegram_status="sent")
    monkeypatch.setattr(telegram.requests, "post", lambda url, json, timeout: FakeResponse())
    call_command("retry_telegram")
    for message in (failed, pending, done):
        message.refresh_from_db()
    assert (failed.telegram_status, failed.telegram_attempts, failed.telegram_last_error) == (
        "sent",
        3,
        "",
    )
    assert pending.telegram_status == "sent"
    assert done.telegram_attempts == 0  # allaqachon yuborilgan: tegilmaydi
    assert "yuborilgan: 2" in capsys.readouterr().out


def test_retry_command_respects_attempt_limit(telegram_on, monkeypatch, settings):
    settings.TELEGRAM_MAX_ATTEMPTS = 5
    exhausted = make_message(telegram_status="failed", telegram_attempts=5)
    calls = []
    monkeypatch.setattr(
        telegram.requests, "post", lambda *a, **k: calls.append(1) or FakeResponse()
    )
    call_command("retry_telegram")
    exhausted.refresh_from_db()
    assert calls == [] and exhausted.telegram_status == "failed"
    # admin "qayta yuborish" (force) limitni hisobga olmaydi
    assert services.deliver(exhausted.pk, force=True) is True


def test_retry_command_when_not_configured(capsys):
    make_message()
    call_command("retry_telegram")
    assert "sozlanmagan" in capsys.readouterr().out
