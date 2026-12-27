# Backend (Django + DRF + PostgreSQL)

`backend/` papkasi: portfolio saytning ommaviy (faqat o'qish) API'si, kontakt formasi va egasi uchun admin. Dizayn qarorlari: [`phase-1-design.md`](phase-1-design.md) (4–9 va 13-bo'limlar).

**Holat:** 2-bosqich tayyor. 194 ta avtomatik test, `ruff`, `makemigrations --check`, `spectacular --fail-on-warn` va `check --deploy` o'tadi. Testlar odatda **SQLite**da yuguradi; 2026-12-27 da hammasi (194) **PostgreSQL 16** ustida ham o'tdi (`DATABASE_URL=postgres://... pytest`), `config.settings.prod` bilan `migrate` + `seed_portfolio` + `check --deploy` ham haqiqiy Postgres'da toza. Docker image Python 3.12 bilan lokal qurilmagan. Render + Neon'ga ko'tarish: [`deploy-render-neon.md`](deploy-render-neon.md).

## Tezkor ishga tushirish (lokal, SQLite)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py seed_portfolio
.venv\Scripts\python manage.py runserver
```

- API: `http://127.0.0.1:8000/api/v1/projects/`
- Swagger UI: `http://127.0.0.1:8000/api/docs/`, OpenAPI: `/api/schema/`
- Admin (dev'da): `http://127.0.0.1:8000/dev-admin/` (`/admin/` ataylab 404)

Dev sozlamalari `config.settings.dev` (standart `manage.py`). Dev'da `SECRET_KEY`, `ADMIN_URL`, `ALLOWED_HOSTS` standart qiymatga ega; production'da **majburiy** (yo'q bo'lsa dastur ishga tushmaydi).

### Admin uchun egasi va 2FA

```powershell
.venv\Scripts\python manage.py createsuperuser
.venv\Scripts\python manage.py create_totp_device <username> --backup-codes 8
```

Buyruq `otpauth://` URI va qo'lda kiritish kalitini chiqaradi: authenticator ilovasiga qo'shing. Zaxira kodlar (har biri bir marta ishlaydi) faqat shu paytda ko'rsatiladi, xavfsiz joyda saqlang. Qurilmani almashtirish: `--reset`.

**Kirish ikki bosqichli** (django-otp xatti-harakati): avval login va parol, "Continue" bosilgach OTP qurilma ro'yxati va kod maydoni chiqadi. Qurilmani (authenticator yoki backup) tanlash shart.

Parol kamida 12 belgi. Login'da 5 ta xato urinishdan keyin IP 1 soatga bloklanadi (429); OTP kodni ketma-ket noto'g'ri kiritish ham sekinlashtiriladi.

## Muhit o'zgaruvchilari

To'liq ro'yxat va izohlar: ildizdagi [`.env.example`](../.env.example). Asosiylari:

| O'zgaruvchi | Prod'da | Izoh |
|---|---|---|
| `SECRET_KEY` | majburiy | ≥ 50 belgi, `dev-` bilan boshlanmasin |
| `ADMIN_URL` | majburiy | tasodifiy yo'l; `admin` ko'rinishidagi qiymat rad etiladi |
| `ALLOWED_HOSTS` | majburiy | vergul bilan; healthcheck uchun `127.0.0.1`/`localhost` o'zi qo'shiladi |
| `DATABASE_URL` | majburiy | `postgres://user:pass@host:5432/db?sslmode=require` yoki `sqlite:///...` |
| `CSRF_TRUSTED_ORIGINS` | kerak | admin formalari HTTPS ortida ishlashi uchun |
| `CORS_ALLOWED_ORIGINS` | kerak | faqat frontend domenlari |
| `NUM_PROXIES` | 1 | Caddy ortida 1, to'g'ridan-to'g'ri ochilsa 0 |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | ixtiyoriy | faqat serverdagi `.env`da; bo'sh bo'lsa xabarlar bazada `pending` bo'lib qoladi |
| `CONTACT_THROTTLE_*`, `READ_THROTTLE_RATE` | ixtiyoriy | standart: 2/min, 5/hour, global 100/day, o'qish 120/min |

`.env` fayl git'ga tushmaydi. Token va chat ID'ni chatga yoki repoga yozmang.

**Render keep-alive (ixtiyoriy, faqat Render'da):**

| O'zgaruvchi | Standart | Izoh |
|---|---|---|
| `RENDER_EXTERNAL_URL` | Render beradi | bor bo'lsagina yoqiladi; qo'lda qo'yilmaydi, lokalda yo'q |
| `KEEPALIVE` | yoqilgan | `0`/`false`/`off`/`no` o'chiradi |
| `KEEPALIVE_INTERVAL` | 600 | soniya, 5..840 oralig'ida cheklanadi |
| `KEEPALIVE_FIRST_DELAY` | 60 | birinchi ping server ko'tarilgach |

## Kontent bilan ishlash

```powershell
manage.py seed_portfolio              # faqat yo'q yozuvlarni yaratadi (admin tahrirlarini bosmaydi)
manage.py seed_portfolio --update     # fayldagi qiymatlar bilan ustiga yozadi
manage.py seed_portfolio --file x.json
manage.py check_content [--strict]    # to'liq bo'lmagan e'lon qilingan kontentni ro'yxatlaydi
```

Seed manbasi: `apps/portfolio/seed/portfolio.json` (frontend `snapshot.json` nusxasi, **yangi fakt qo'shilmagan**). Hozirgi holat: 1 profil, 5 tajriba yozuvi, 10 ko'nikma, 8 loyiha.

Qoidalar:
- Loyiha saytda ko'rinishi uchun **Is published** belgilanadi (yangi loyiha standart holda yashirin).
- **Yangi maydonlar (2026-12-27, migratsiya `0002`):** `Profile.youtube_url`; `Skill.category = ai` (seed: 10 ta AI vositasi, jami 20 ta ko'nikma). Seed fayli yangilandi, shuning uchun mavjud bazada `seed_portfolio --update` kerak (admin tahrirlari ustidan yoziladi: avval zaxiralang).
- Asosiy loyihalar (2026-12-27 dan): **youtube-automation, Qozon (slug `qozon`, repo `kitchen`), myCloud** (Barber o'rniga). Uchala asosiy loyihaning case study matnini egasi **2026-12-27 da tasdiqladi**: seed'da `case_study_reviewed=True`, API `case_study`ni beradi (adminda belgini olib tashlasa yana `null` bo'ladi). Barber oddiy loyiha bo'ldi: qoralamasi bazada saqlangan, lekin frontend asosiy bo'lmagan loyihaning case study'sini ko'rsatmaydi.
- Rasmlar (screenshotlar) adminda "Project images" qatorida yuklanadi: JPEG/PNG/WebP, ≤ 5 MB, har tomoni ≤ 6000 px; bitta cover. Hozir hech bir loyihada rasm yo'q (`check_content` shuni ko'rsatadi).
- Adminda kontent o'zgargach sayt o'zi yangilanmaydi: frontend kontentni **build vaqtida** oladi. Qayta build (Vercel redeploy) kerak; tafsilot [`snapshot.md`](snapshot.md).

## Kontakt va Telegram

`POST /api/v1/contact/` → throttle → honeypot → validatsiya → bazaga yozish → (commit'dan keyin) Telegram. Telegram ishlamasa ham xabar yo'qolmaydi va javob 201 bo'ladi.

Yuborilmay qolganlarni qayta yuborish:

```powershell
manage.py retry_telegram --limit 50
```

Production'da buni cron yoki systemd timer bilan **har 5 daqiqada** ishga tushiring (konteynerda: `docker compose -f docker-compose.prod.yml exec backend python manage.py retry_telegram`). Adminda ham "Telegramga qayta yuborish" amali bor. Har xabar ko'pi bilan `TELEGRAM_MAX_ATTEMPTS` (standart 5) marta urinadi.

Xavfsizlik: bazaga va log'ga faqat xato **turi** yoziladi (`ConnectionError`, `http_401`), chunki token Telegram URL'ining ichida; `urllib3`/`requests` logger'lari `WARNING` darajasiga qo'yilgan.

## Testlar va tekshiruvlar

```powershell
cd backend
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m ruff check .
.venv\Scripts\python -m ruff format --check .
.venv\Scripts\python manage.py makemigrations --check --dry-run
.venv\Scripts\python manage.py spectacular --fail-on-warn --file schema.yml
```

Testlar nimani tekshiradi (`tests/`):

| Fayl | Mavzu |
|---|---|
| `test_api_portfolio.py` | e'lon qilinmagan loyiha list/detail/ichma-ich'da yo'q (404), skills va images filtri, keshlash sarlavhalari, `/api/auth` yo'qligi, CORS, health |
| `test_contact.py` | validatsiya, honeypot, throttle (IP bo'yicha, global, soxta `X-Forwarded-For`), Telegram xatosi, token sizmasligi, qayta yuborish |
| `test_models_and_images.py` | singleton Profile, cover cheklovi, rasm validatsiyasi (soxta kengaytma, bomba, EXIF), URL va JSON validatorlari |
| `test_admin_security.py` | admin yo'li, parol+OTP, OTP throttle, axes bloklash (IP bo'yicha, soxta header), parol validatorlari |
| `test_schema_and_seed.py` | OpenAPI ogohlantirishsiz, Swagger UI CSP, seed idempotent va frontend `snapshot.json` bilan bir xil shakl |
| `test_prod_settings.py` | **haqiqiy** `config.settings.prod`: `check --deploy` toza, majburiy env'siz ishga tushmaydi, HSTS/CSP/cookie bayroqlari, HTTP→HTTPS, `/admin/` 404, CORS |

PostgreSQL bilan yurgizish: `DATABASE_URL=postgres://... pytest`.

## Docker va deploy fayllari (Docker image qurilishi sinalmagan)

| Fayl | Vazifa |
|---|---|
| `backend/Dockerfile`, `backend/entrypoint.sh` | ko'p bosqichli image, root bo'lmagan foydalanuvchi, gunicorn, healthcheck; entrypoint `migrate` va `createcachetable` ni ishga tushiradi (`ENTRYPOINT ["sh", "./entrypoint.sh"]`: Windows'dan Git'ga tushganda bajariladigan huquq yo'qolishi mumkin) |
| `render.yaml` | Render Blueprint: backend (Docker, bepul) + frontend (statik sayt); baza Neon'da. Yo'riqnoma: [`deploy-render-neon.md`](deploy-render-neon.md) |
| `.gitattributes` | `*.sh` va `Dockerfile` har doim LF (CRLF shebang'ni buzadi) |
| `docker-compose.yml` | lokal: PostgreSQL + `runserver` |
| `docker-compose.prod.yml`, `deploy/Caddyfile` | VPS: PostgreSQL + gunicorn + Caddy (avto-HTTPS, `/media/` to'g'ridan-to'g'ri) |
| `.env.example` | barcha sozlamalar, sirlarsiz |

> **Eslatma:** bu fayllar yozilgan, lekin Docker daemon bo'lmagani uchun **ishga tushirib ko'rilmagan**. Birinchi `docker compose ... up --build`da kichik tuzatishlar chiqishi mumkin. Serverga hech narsa yuborilmagan va u yerda buyruq ishga tushirilmagan.

Prod'ga ko'tarish (VPS, qisqacha):

```powershell
cp .env.example .env      # to'ldiring
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml exec backend python manage.py createsuperuser
docker compose -f docker-compose.prod.yml exec backend python manage.py create_totp_device <username> --backup-codes 8
docker compose -f docker-compose.prod.yml exec backend python manage.py seed_portfolio
```

Baza zaxirasi va tiklash:

```powershell
docker compose -f docker-compose.prod.yml exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > backup.dump
docker compose -f docker-compose.prod.yml exec -T db sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists' < backup.dump
```

(Yuklangan rasmlar `media` volume'da: uni ham zaxiralang.) To'liq README, CI va tiklashni sinash 6-bosqichda.

## Render keep-alive

Tekin Render servisi 15 daqiqa tashqi so'rovsiz uxlaydi (keyingi kirish ~1 daqiqa). `backend/apps/common/keepalive.py` fon oqimi (daemon, faqat standart kutubxona) har 10 daqiqada servisning **ochiq** manzili (`RENDER_EXTERNAL_URL`) dagi `/healthz`ga GET yuboradi, `User-Agent: keepalive`, timeout 30 s. `/healthz` (`apps/common/views.py`) autentifikatsiyasiz, bazasiz (`/api/v1/health/` esa bazani tekshiradi, shuning uchun ping uchun ishlatilmadi: Neon'ni ham uyg'otardi).

- Ishga tushirish joyi: faqat `config/wsgi.py` (`keepalive.start()`); `manage.py`, testlar, `migrate`, `collectstatic` ochmaydi. Har gunicorn worker o'z oqimini ochadi (3 worker = 10 daqiqada 3 ta yengil so'rov).
- Tarmoq xatosi yoki 4xx/5xx serverni yiqitmaydi: ogohlantirish log'ga yoziladi, keyingi urinish davom etadi. Ishga tushganda log'da bir marta `[keepalive] yoqildi: <url> har 600 soniyada` chiqadi.
- Render'da `ALLOWED_HOSTS` ichida servisning `*.onrender.com` hosti bo'lishi shart, aks holda har ping `DisallowedHost` (400) xatosini log'ga yozadi.
- **Cheklov:** usul faqat servis uyg'oq bo'lganda ishlaydi. Render servisni o'zi qayta ishga tushirsa (deploy, nosozlik) oqim qaytadan boshlanadi; allaqachon uxlab qolgan servisni uyg'otmaydi. Eng ishonchli qo'shimcha himoya: tashqi monitor (cron-job.org yoki UptimeRobot) `/healthz`ga.
- **Soat narxi:** bitta servisni 24/7 uyg'oq tutish oyiga ~744 soat (workspace'ning 750 tekin soatidan deyarli hammasi). Qozon va Barber demo servislari shu workspace'da bo'lsa, soat tugagach ular ham to'xtaydi; egasi portfolio yagona 24/7 loyiha ekanini tasdiqladi (2026-12-27).

## Loyiha tushuntirishi (`description`)

`Project.description_uz/en` (admin'da "Description") endi seed va frontend snapshot'ga kiradi. Ro'yxat API'sida (`/projects/`) yo'q, detail API'sida (`/projects/<slug>/`) `description: {uz, en}` bor; build-snapshot detail'dan oladi. Format: markdown'ning kichik qismi (`## sarlavha`, `- ro'yxat`, `1. tartibli ro'yxat`, abzats, `kod`); frontend uni xavfsiz parser bilan chiqaradi, HTML qabul qilinmaydi. Jonli havolasi (`live_url`) bo'lmagan loyihada tushuntirish **majburiy** (frontend rasmni shu sahifaga bog'laydi): testda tekshiriladi. Seed `--update` admin tahrirlarini ustiga yozadi, shuning uchun productionda avval nusxa oling.

## Ma'lum cheklovlar

- E'lon qilinmagan loyihaning rasm fayli URL ma'lum bo'lsa ochiladi (nomi UUID, topib bo'lmaydi, lekin "himoyalangan" emas).
- `Caddy` ortida `NUM_PROXIES=1` to'g'ri; boshqa sxemada (masalan Cloudflare + Caddy) qiymatni o'zgartirish kerak, aks holda throttle va axes noto'g'ri IP'ga tayanadi.
- Throttle keshi `DatabaseCache`: kichik trafik uchun yetarli; ko'paysa Redis'ga o'tiladi.
