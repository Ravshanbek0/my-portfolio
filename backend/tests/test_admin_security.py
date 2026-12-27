import re
import time

import pytest
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management import CommandError, call_command
from django_otp.oath import TOTP
from django_otp.plugins.otp_static.models import StaticDevice
from django_otp.plugins.otp_totp.models import TOTPDevice

from apps.contact.models import ContactMessage
from apps.portfolio.models import Profile, Project

from .conftest import make_project

pytestmark = pytest.mark.django_db

LOGIN = "/test-admin/login/"
PASSWORD = "S0me-Very-Long-Pass!"


def token_for(device, offset=0):
    totp = TOTP(device.bin_key, device.step, device.t0, device.digits, device.drift)
    totp.time = time.time() + offset
    return f"{totp.token():0{device.digits}d}"


def login(client, username="owner", password=PASSWORD, token="", device=None, **headers):
    """Django-otp admin kirishi ikki bosqichli: 1) parol, 2) qurilma + kod. Bu yerda ikkalasi birga yuboriladi."""
    data = {
        "username": username,
        "password": password,
        "otp_token": token,
        "otp_device": device.persistent_id if device else "",
    }
    return client.post(LOGIN, data, **headers)


# --- URL va 2FA ---------------------------------------------------------------------------------


def test_default_admin_path_does_not_exist_but_configured_one_does(client, owner, otp_device):
    assert client.get("/admin/").status_code == 404
    assert client.get("/admin/login/").status_code == 404
    page = client.get("/test-admin/login/")
    assert page.status_code == 200 and b'name="password"' in page.content
    # Birinchi bosqich (faqat parol): to'g'ri bo'lsa OTP maydonlari paydo bo'ladi, hali kirmaydi
    step_one = login(client)
    assert step_one.status_code == 200 and b'name="otp_token"' in step_one.content
    assert client.get("/test-admin/").status_code == 302


def test_wrong_password_does_not_reveal_otp_fields(client, owner, otp_device):
    response = login(client, password="wrong-password")
    assert response.status_code == 200 and b'name="otp_token"' not in response.content


def test_admin_requires_login_and_hides_everything(client):
    response = client.get("/test-admin/")
    assert response.status_code == 302 and "/test-admin/login/" in response["Location"]
    assert client.get("/test-admin/portfolio/project/").status_code == 302


def test_password_alone_is_not_enough(client, owner, otp_device):
    response = login(client, token="", device=otp_device)
    assert response.status_code == 200  # forma qayta ko'rsatiladi (xato bilan)
    assert client.get("/test-admin/").status_code == 302


def test_wrong_token_is_rejected(client, owner, otp_device):
    assert login(client, token="000000", device=otp_device).status_code == 200
    assert client.get("/test-admin/").status_code == 302


def test_correct_password_and_token_logs_in(client, owner, otp_device):
    response = login(client, token=token_for(otp_device), device=otp_device)
    assert response.status_code == 302
    assert client.get("/test-admin/").status_code == 200


def test_user_without_2fa_device_cannot_log_in_at_all(client, owner):
    assert login(client, token="123456").status_code == 200
    assert client.get("/test-admin/").status_code == 302


def test_logged_in_user_without_otp_verification_is_sent_to_login(client, owner):
    client.force_login(owner)  # parol bor, OTP tasdig'i yo'q
    response = client.get("/test-admin/")
    assert response.status_code == 302 and "login" in response["Location"]


def test_non_staff_user_cannot_use_admin(client, django_user_model):
    user = django_user_model.objects.create_user("plain", "p@example.com", PASSWORD)
    device = TOTPDevice.objects.create(user=user, confirmed=True)
    response = login(client, username="plain", token=token_for(device), device=device)
    assert response.status_code == 200
    assert client.get("/test-admin/").status_code == 302


def test_otp_throttle_blocks_immediate_retry_even_with_correct_token(client, owner, otp_device):
    login(client, token="000000", device=otp_device)
    login(client, token="111111", device=otp_device)
    response = login(
        client, token=token_for(otp_device), device=otp_device
    )  # to'g'ri kod, lekin darhol keyin
    assert response.status_code == 200  # throttle: kirish yo'q
    assert client.get("/test-admin/").status_code == 302


def test_axes_locks_out_after_five_wrong_passwords(client, owner, otp_device):
    for _ in range(4):
        assert login(client, password="wrong-password").status_code == 200
    assert login(client, password="wrong-password").status_code == 429  # 5-xato: blok
    blocked = login(client, token=token_for(otp_device), device=otp_device)
    assert blocked.status_code == 429  # to'g'ri parol va kod bilan ham kirib bo'lmaydi
    assert client.get("/test-admin/").status_code == 302


def test_axes_lockout_is_per_ip_not_global(client, owner, otp_device):
    for _ in range(5):
        login(client, password="wrong-password", REMOTE_ADDR="203.0.113.5")
    blocked = login(
        client, token=token_for(otp_device), device=otp_device, REMOTE_ADDR="203.0.113.5"
    )
    assert blocked.status_code == 429
    # Boshqa IP (proxy sarlavhasi yo'q: REMOTE_ADDR ishlatiladi) bloklanmagan
    other = login(
        client, token=token_for(otp_device), device=otp_device, REMOTE_ADDR="198.51.100.77"
    )
    assert other.status_code == 302


def test_axes_lockout_follows_real_client_ip_behind_proxy_not_spoofed_header(
    client, owner, otp_device
):
    for i in range(5):  # hujumchi har safar boshqa soxta IP yozadi, haqiqiy (oxirgi) esa bir xil
        login(client, password="bad", HTTP_X_FORWARDED_FOR=f"1.1.1.{i}, 203.0.113.5")
    blocked = login(
        client,
        token=token_for(otp_device),
        device=otp_device,
        HTTP_X_FORWARDED_FOR="9.9.9.9, 203.0.113.5",
    )
    assert blocked.status_code == 429


def test_password_validators_enforce_length_12():
    with pytest.raises(ValidationError):
        validate_password("Short1!aA")
    with pytest.raises(ValidationError):
        validate_password("password1234")  # keng tarqalgan
    with pytest.raises(ValidationError):
        validate_password("123456789012")
    validate_password("correct-horse-battery-9")


# --- admin ishlashi -----------------------------------------------------------------------------


def test_admin_pages_render_with_strict_csp_and_no_inline_script(admin_client):
    make_project("p")
    for url in (
        "/test-admin/",
        "/test-admin/portfolio/project/",
        "/test-admin/portfolio/project/add/",
        "/test-admin/portfolio/skill/add/",
        "/test-admin/portfolio/profile/add/",
        "/test-admin/portfolio/experience/add/",
        "/test-admin/contact/contactmessage/",
    ):
        response = admin_client.get(url)
        assert response.status_code == 200, url
        csp = response["Content-Security-Policy"]
        assert (
            "script-src 'self'" in csp
            and "unsafe-inline" not in csp.split("script-src")[1].split(";")[0]
        )
        assert "frame-ancestors 'none'" in csp
        html = response.content.decode()
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html), f"inline <script> in {url}"


def test_profile_admin_blocks_second_record_and_deletion(admin_client):
    assert admin_client.get("/test-admin/portfolio/profile/add/").status_code == 200
    Profile.objects.create(full_name="One")
    assert admin_client.get("/test-admin/portfolio/profile/add/").status_code == 403
    assert admin_client.get("/test-admin/portfolio/profile/1/delete/").status_code == 403


def test_project_admin_warns_about_incomplete_main_case_study(admin_client):
    data = {
        "slug": "kitchen",
        "title_uz": "Kitchen",
        "title_en": "Kitchen",
        "is_published": "on",
        "is_main": "on",
        "order": "1",
        "status": "",
        "architecture": "{}",
        "images-TOTAL_FORMS": "0",
        "images-INITIAL_FORMS": "0",
        "images-MIN_NUM_FORMS": "0",
        "images-MAX_NUM_FORMS": "1000",
    }
    response = admin_client.post("/test-admin/portfolio/project/add/", data, follow=True)
    assert response.status_code == 200
    assert Project.objects.filter(slug="kitchen").exists()
    text = response.content.decode()
    assert "case study is incomplete" in text  # to'sib qo'ymaydi, ogohlantiradi
    assert "without a cover image" in text


def test_project_admin_rejects_two_covers_in_one_save(admin_client):
    from .conftest import image_file

    project = make_project("p")
    data = {
        "slug": "p",
        "title_uz": "p",
        "title_en": "p",
        "order": "0",
        "status": "",
        "architecture": "{}",
        "images-TOTAL_FORMS": "2",
        "images-INITIAL_FORMS": "0",
        "images-MIN_NUM_FORMS": "0",
        "images-MAX_NUM_FORMS": "1000",
        "images-0-image": image_file(),
        "images-0-alt_uz": "a",
        "images-0-alt_en": "a",
        "images-0-order": "0",
        "images-0-is_cover": "on",
        "images-1-image": image_file(),
        "images-1-alt_uz": "b",
        "images-1-alt_en": "b",
        "images-1-order": "1",
        "images-1-is_cover": "on",
    }
    response = admin_client.post(f"/test-admin/portfolio/project/{project.pk}/change/", data)
    assert response.status_code == 200  # IntegrityError (500) emas: forma xato bilan qaytadi
    assert b"only one cover image" in response.content
    assert project.images.count() == 0


def test_contact_admin_is_read_only_and_actions_work(admin_client, telegram_on, monkeypatch):
    from apps.contact import telegram

    message = ContactMessage.objects.create(
        name="Ali",
        email="a@example.com",
        message="Salom, bu sinov xabari.",
        telegram_status="failed",
    )
    assert admin_client.get("/test-admin/contact/contactmessage/add/").status_code == 403

    change = admin_client.get(f"/test-admin/contact/contactmessage/{message.pk}/change/")
    assert change.status_code == 200
    html = change.content.decode()
    assert 'name="message"' not in html and 'name="email"' not in html  # faqat o'qiladi
    assert 'name="is_read"' in html

    url = "/test-admin/contact/contactmessage/"
    admin_client.post(url, {"action": "mark_as_read", "_selected_action": [message.pk]})
    message.refresh_from_db()
    assert message.is_read is True

    class Ok:
        status_code = 200

    monkeypatch.setattr(telegram.requests, "post", lambda url, json, timeout: Ok())
    admin_client.post(url, {"action": "retry_telegram", "_selected_action": [message.pk]})
    message.refresh_from_db()
    assert message.telegram_status == "sent"


# --- boshqaruv buyruqlari -----------------------------------------------------------------------


def test_create_totp_device_command(owner, capsys):
    call_command("create_totp_device", "owner", "--backup-codes", "3")
    out = capsys.readouterr().out
    device = TOTPDevice.objects.get(user=owner)
    assert device.confirmed and "otpauth://totp/" in out and "Portfolio" in out
    assert len(re.findall(r"^  [a-z0-9]{8}$", out, flags=re.M)) == 3
    assert StaticDevice.objects.get(user=owner).token_set.count() == 3

    with pytest.raises(CommandError, match="--reset"):
        call_command("create_totp_device", "owner")
    old_key = device.key
    call_command("create_totp_device", "owner", "--reset")
    assert TOTPDevice.objects.get(user=owner).key != old_key
    assert not StaticDevice.objects.filter(user=owner).exists()


def test_create_totp_device_rejects_unknown_and_non_staff(django_user_model):
    with pytest.raises(CommandError, match="topilmadi"):
        call_command("create_totp_device", "ghost")
    django_user_model.objects.create_user("plain", "p@example.com", PASSWORD)
    with pytest.raises(CommandError, match="is_staff"):
        call_command("create_totp_device", "plain")


def test_check_content_lists_problems_and_strict_fails(capsys):
    make_project("kitchen", is_main=True)
    call_command("check_content")
    out = capsys.readouterr().out
    assert (
        "Profil yaratilmagan" in out
        and "kitchen: asosiy loyiha" in out
        and "cover rasm yo'q" in out
    )
    with pytest.raises(CommandError):
        call_command("check_content", "--strict")
