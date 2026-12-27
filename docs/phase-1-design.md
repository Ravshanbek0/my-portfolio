# Portfolio sayt — 1-bosqich: savollar, dizayn, baza sxemasi, API

Holat (2026-12-25): **qisman tasdiqlangan.**
- Dizayn yo'nalishi: **C — Blueprint** (tanlandi)
- Baza sxemasi (4-bo'lim) va API (5-bo'lim): **tasdiqlandi**
- A1–A8 javoblari: **kutilmoqda**, 9-bo'lim (texnik tanlovlar) alohida e'tiroz bildirilmadi
- 2-bosqich (backend) A1–A8 javoblari va "boshla" ruxsatisiz boshlanmaydi.

---

## 0. Nimani topdim

- `portfolio-sayt` papkasi **bo'sh**. Saqlab qoladigan kod yo'q, noldan boshlanadi.
- "UPDATE" xabaringiz "yuqoridagi" asl topshiriqqa tayanadi: loyihalar ro'yxati, Oqsoqol AI, dizayn talablari va hokazo. Bu sessiyada o'sha qism **yo'q**. Shuning uchun loyihalar, ularning arxitekturasi va natijalari haqida **hech narsa uydirmayman**. Ularni siz berasiz (1-bo'lim).
- Seed buyrug'i va case study maydonlari faqat siz bergan faktlar bilan to'ladi. Noma'lum maydon bo'sh qoladi, sayt bo'sh blokni ko'rsatmaydi.

---

## 1. Savollar

### A. 2-bosqichdan oldin kerak (bloklovchi)

| # | Savol |
|---|-------|
| A1 | Asl topshiriqning "yuqoridagi" qismini qayta yuboring: loyihalar ro'yxati, sahifa bo'limlari, ohang va dizayn talablari, boshqa cheklovlar. |
| A2 | **Har bir loyiha uchun:** nomi; 1 qatorli tavsif (uz/en); sizning rolingiz (yakka yoki jamoa, nimani qildingiz); texnologiyalar; holati; yili; havolalar (jonli sayt, GitHub, docs); skrinshotlar va ularning alt matni (uz/en). |
| A3 | **Asosiy (main) loyihalar uchun** (qaysilari asosiy ekanini ham ayting): (a) arxitektura komponentlari va ular orasidagi bog'lanish; (b) ma'lumot oqimi qadamlari; (c) **bitta** qiyin backend muammosi; (d) sizning yechimingiz; (e) natija, faqat haqiqiy raqam bo'lsa. |
| A3-JWT | **Oqsoqol AI:** JWT'da aynan nima qildingiz? Masalan: access/refresh muddatlari, refresh rotation, token saqlash joyi, bekor qilish (revocation), rollar. Faqat rostini yozing. |
| A4 | `status` maydonini **loyiha holati** deb oldim (`live` / `in_development` / `archived`), `published` esa alohida ko'rinish bayrog'i. To'g'rimi? |
| A5 | **Profil:** ism; hero matni (taklif: *"Fullstack developer: Python/Django, PostgreSQL, React"* va uzbekcha varianti); qisqa bio (uz/en); shahar; ochiq email kerakmi yoki faqat forma; Telegram/GitHub/LinkedIn; CV (PDF) kerakmi. |
| A6 | **Tillar:** standart til uz'mi en'mi? URL tuzilmasi `/uz/...` va `/en/...` (tavsiya). Uzbek faqat lotin yozuvidami? |
| A7 | **Dizayn yo'nalishi:** A, B yoki C (2-bo'lim). |
| A8 | **Diagramma formati:** (1) JSON `nodes/edges` + React'da SVG (tavsiya); (2) Mermaid matni; (3) tayyor SVG/PNG yuklash. |

### B. Keyinroq kerak (4–6 bosqich)

| # | Savol |
|---|-------|
| B1 | Domenlar: frontend va `api.` subdomen. DNS'ni kim boshqaradi? |
| B2 | VPS: OS, RAM/CPU, Docker o'rnatilganmi, 80/443 portlar bandmi (boshqa sayt yoki nginx bormi)? |
| B3 | GitHub repo **public** bo'ladimi? "How this site is built" bloki kodga havola beradi, private repo'ga havola ishlamaydi. |
| B4 | Telegram bot tayyormi (BotFather)? **Token va chat ID'ni chatga yozmang.** Ularni serverda `.env` ga o'zingiz qo'yasiz. |
| B5 | Zaxira nusxalar VPS'dan **tashqarida** qayerda saqlanadi (S3/Backblaze/boshqa server)? |
| B6 | Kontent o'zgargach qayta build: README'da Vercel Deploy Hook yetadimi, yoki adminda "Saytni yangilash" tugmasi ham kerakmi? |
| B7 | Kontakt xabarlarda IP'ni xom holda emas, **hash** qilib saqlashga rozimisiz (tavsiya, maxfiylik uchun)? |

---

## 2. Dizayn yo'nalishlari

Hammasida: Tailwind **design token**lar (CSS o'zgaruvchilar), light/dark, shriftlar o'zimizda hosting qilinadi (CDN yo'q). Yo'nalishni keyin almashtirish arzon.

> **Uzbek belgilari:** shrift `oʻ`, `gʻ` (U+02BB, U+02BC) va `'` belgilarini to'g'ri chiqarishi **tekshiriladi**. Bu tanlovda shart.

| | **A — Terminal** | **B — Editorial** | **C — Blueprint** (tavsiya) |
|---|---|---|---|
| Kayfiyat | qorong'i, muhandislik | iliq, jurnal uslubi | sxema/chizma, aniq to'r |
| Fon / matn | `#0B0F14` / `#E6EDF3` | `#FAF7F2` / `#1B1B1F` | `#F6F8FB` / `#0F172A` (dark: `#0B1220`) |
| Aksent | `#3DDC97` | `#C2410C` | `#2563EB` |
| Shrift | JetBrains Mono + Inter | Fraunces (sarlavha) + Inter | IBM Plex Sans + IBM Plex Mono |
| Diagrammalar | yashil chiziqli | oddiy chiziq rasm | **sayt uslubining o'zi** (to'r, nodlar) |
| Kuchli tomoni | backend'ni darrov ko'rsatadi | case study o'qishga qulay | diagramma va dizayn bir butun, ajralib turadi |
| Zaif tomoni | juda ko'p uchraydi | "texnik" tuyulmasligi mumkin | to'r me'yoridan oshsa shovqinli bo'ladi |

**Tavsiya: C.** Sizning asosiy dalilingiz backend case study'lari, diagrammalar esa shu dalilning yuzi. C'da diagramma "ustiga qo'yilgan rasm" emas, dizaynning tabiiy qismi. Ranglar kontrasti (WCAG AA) 5-bosqichda o'lchanadi, yuqoridagi hex qiymatlar boshlang'ich.

**Sahifa tuzilmasi (hamma yo'nalishda bir xil):**
`Hero` → `Skills` (backend birinchi) → `Projects` → `About` → `How this site is built` → `Contact`.
Asosiy loyiha uchun alohida sahifa `/{lang}/projects/{slug}`: arxitektura diagrammasi, ma'lumot oqimi, "qiyin muammo va yechim". Alohida sahifa SEO va ulashish uchun yaxshi.

---

## 3. Umumiy arxitektura

```
Brauzer ──► Vercel: statik React + snapshot (kontent shu yerda, API kerak emas)
   │
   └─ faqat kontakt formasi:  POST https://api.<domen>/api/v1/contact/
                                  │
                       Caddy (HTTPS, avtomatik sertifikat)
                                  │
                       Gunicorn → Django + DRF ──► PostgreSQL
                                  │
                                  └─► Telegram Bot API (xato bo'lsa ham xabar bazada qoladi)

Siz ──► Django admin (yashirin URL + parol + TOTP) ──► PostgreSQL

Build vaqti: Vercel build ──► GET /api/v1/* ──► snapshot (JSON + rasmlar) ──► statik sayt
```

**Monorepo:**

```
portfolio-sayt/
├─ backend/
│  ├─ config/settings/{base,dev,prod,test}.py
│  ├─ apps/portfolio/   # Profile, Skill, Project, ProjectImage, API, admin, seed
│  ├─ apps/contact/     # ContactMessage, Telegram xizmati, throttle
│  ├─ apps/common/      # mixinlar, rasm validatori, xato handler
│  └─ tests/
├─ frontend/            # React + Vite + TS + Tailwind, scripts/build-snapshot.mjs
├─ docker-compose.yml           # dev: db + backend (+ frontend)
├─ docker-compose.prod.yml      # prod: db + backend + caddy
├─ .env.example
├─ .github/workflows/ci.yml
└─ docs/ + README.md
```

---

## 4. Ma'lumotlar bazasi sxemasi (PostgreSQL)

```mermaid
erDiagram
    PROJECT ||--o{ PROJECT_IMAGE : "rasmlari"
    PROJECT }o--o{ SKILL : "texnologiyalari"

    PROFILE {
        int id PK "singleton"
        string full_name
        string headline_uz
        string headline_en
        text bio_uz
        text bio_en
        string location_uz "2026-12-26: ikki tilli bo'ldi"
        string location_en
        string public_email "ixtiyoriy"
        string telegram_username
        string github_url
        string linkedin_url
        image avatar
        file resume_uz "ixtiyoriy"
        file resume_en "ixtiyoriy"
        datetime updated_at
    }
    EXPERIENCE {
        int id PK "2026-12-26: CV uchun qo'shildi (ish va taʼlim bitta jadvalda)"
        string kind "work | education"
        string organization "kompaniya, jamoa yoki o'quv markaz"
        string title_uz "lavozim yoki kurs nomi, ixtiyoriy"
        string title_en
        string note_uz "1-2 gap, ixtiyoriy"
        string note_en
        json projects "loyiha nomlari (matn ro'yxati)"
        date start "ixtiyoriy, oy aniqligida"
        date end "null = hozirgacha (work)"
        int order
        bool is_published
    }
    SKILL {
        int id PK
        string name_uz
        string name_en
        string note_uz "masalan JWT, sessions"
        string note_en
        string category "backend database devops frontend other"
        int order
        bool is_published
    }
    PROJECT {
        int id PK
        string slug UK
        string title_uz
        string title_en
        string summary_uz
        string summary_en
        text description_uz "markdown"
        text description_en "markdown"
        string role_uz
        string role_en
        int year
        string status "live in_development archived"
        bool is_main "case study bor"
        bool is_published
        int order
        string live_url
        string source_url
        string docs_url
        json architecture "nodes va edges"
        text data_flow_uz "har qadam yangi qatorda"
        text data_flow_en
        text challenge_uz
        text challenge_en
        text solution_uz
        text solution_en
        datetime created_at
        datetime updated_at
    }
    PROJECT_IMAGE {
        int id PK
        int project_id FK
        image image "uuid nom, width/height saqlanadi"
        string alt_uz
        string alt_en
        int order
        bool is_cover
    }
    CONTACT_MESSAGE {
        int id PK
        string name
        string email
        text message
        string locale "uz en"
        string ip_hash "HMAC, xom IP emas"
        string user_agent
        bool is_read
        string telegram_status "pending sent failed"
        int telegram_attempts
        string telegram_last_error "token yo'q"
        datetime telegram_sent_at
        datetime created_at
    }
```

**Qarorlar:**

- **Ikki tilli maydonlar:** alohida `*_uz` / `*_en` ustunlar. Qo'shimcha kutubxona yo'q, adminda ochiq ko'rinadi, API ikkala tilni birga qaytaradi (snapshot ikkala tilni oladi, til almashtirish oflayn ishlaydi).
- **Singleton Profile:** `CheckConstraint(id = 1)` va adminda ikkinchi yozuvni qo'shish taqiqlanadi.
- **Cover rasm:** `UniqueConstraint(project, condition=is_cover)`: loyihada bitta cover bo'ladi, bazaning o'zi kafolatlaydi.
- **Indekslar:** `Project(is_published, order)`; `ContactMessage(telegram_status, created_at)` qisman, faqat `sent` bo'lmaganlar uchun (qayta yuborishni tez topish).
- **Case study maydonlari** bo'sh bo'lishi mumkin. `is_main` loyiha ularsiz publish qilinsa, adminda **ogohlantirish** chiqadi (to'sib qo'ymaydi). `manage.py check_content` to'liq bo'lmagan asosiy loyihalarni ro'yxatlaydi.
- **Rasm yuklash:** faqat JPEG/PNG/WebP. Pillow bilan **haqiqiy dekodlash** (kengaytma va `Content-Type`'ga ishonilmaydi); hajm ≤ 5 MB; o'lcham ≤ 6000 px (decompression bomb'dan himoya); EXIF olib tashlanadi; fayl nomi UUID. **SVG yuklash taqiqlanadi** (XSS xavfi).
- **ContactMessage adminda:** kontent maydonlari faqat o'qiladi, qo'shish yo'q (xabar faqat API orqali keladi). Amallar: "O'qilgan deb belgilash", "Telegramga qayta yuborish".

**Ma'lum cheklov:** nashr qilinmagan loyihaning rasm fayli to'g'ridan-to'g'ri URL bo'yicha ochiladi (agar kimdir URL'ni bilsa). Fayl nomi UUID bo'lgani uchun topib bo'lmaydi, lekin "yashirin" degani "himoyalangan" emas. Ro'yxatda va detail'da ular API orqali ko'rinmaydi.

---

## 5. API dizayni

Prefiks `/api/v1/`. Hammasi anonim, JWT yo'q, ro'yxatdan o'tish yo'q. Ommaviy endpointlarda `authentication_classes = []` (shuning uchun CSRF kerak emas).

| Metod | URL | Vazifa | Eslatma |
|---|---|---|---|
| GET | `/api/v1/profile/` | profil (singleton) | yozuv yo'q bo'lsa 404 |
| GET | `/api/v1/experience/` | tajriba va taʼlim vaqt chizig'i (CV sahifasi uchun) | `order` bo'yicha; 2026-12-26 qo'shildi |
| GET | `/api/v1/skills/` | e'lon qilingan ko'nikmalar | `order` bo'yicha, backend birinchi (seed shuni belgilaydi) |
| GET | `/api/v1/projects/` | e'lon qilingan loyihalar (qisqa) | pagination yo'q, ko'p bo'lmaydi |
| GET | `/api/v1/projects/{slug}/` | loyiha to'liq (rasmlar, ko'nikmalar, case study) | **e'lon qilinmagan = 404** (403 emas, mavjudligi sezilmasin) |
| POST | `/api/v1/contact/` | xabar yuborish | 201 / 400 / 429 |
| GET | `/api/v1/health/` | Docker healthcheck, uptime | bazani tekshiradi |
| GET | `/api/schema/` | OpenAPI 3 | drf-spectacular |
| GET | `/api/docs/` | Swagger UI | assetlar `drf-spectacular-sidecar` bilan o'zimizda (CSP qattiq qoladi) |
| — | `/<ADMIN_URL>/` | Django admin | standart `/admin/` **yo'q** |

**Matn maydonlari shakli:** `{"uz": "...", "en": "..."}`. Quyida **to'ldirilmagan namuna**, haqiqiy qiymatlar siz bergan faktlardan keladi:

```json
{
  "slug": "<slug>",
  "title": { "uz": "<sarlavha>", "en": "<title>" },
  "summary": { "uz": "...", "en": "..." },
  "status": "live",
  "is_main": true,
  "year": null,
  "skills": [{ "name": { "uz": "...", "en": "..." }, "category": "backend" }],
  "images": [{ "url": "...", "width": 0, "height": 0, "alt": { "uz": "...", "en": "..." }, "is_cover": true }],
  "links": { "live": null, "source": null, "docs": null },
  "case_study": {
    "architecture": { "nodes": [], "edges": [] },
    "data_flow": { "uz": [], "en": [] },
    "challenge": { "uz": "", "en": "" },
    "solution": { "uz": "", "en": "" }
  }
}
```

`case_study` bo'sh bo'lsa `null` qaytadi va frontend blokni yashiradi.

**Qoidalar (testlar bilan tasdiqlanadi):**
1. Barcha queryset'lar `.published()` orqali: list, detail, **ichma-ich** `skills` va `images`.
2. GET'larda `Cache-Control: public, max-age=300`. Kontakt va health'da yo'q.
3. Zaxira throttle: anonim o'qish 120/min.

**Kontakt so'rovi / javobi**

```json
POST /api/v1/contact/
{ "name": "...", "email": "...", "message": "...", "locale": "uz", "website": "" }
```

- `website`, **honeypot**: ko'rinmas maydon. To'ldirilsa, javob 201 (bot bilmasin), lekin **saqlanmaydi** va Telegramga yuborilmaydi; faqat log'ga son yoziladi.
- Validatsiya: `name` 2–100; `email` to'g'ri format; `message` 10–2000 belgi; null-bayt va boshqaruv belgilari tozalanadi; `locale ∈ {uz, en}`.
- **201** `{"status": "received"}`. Telegram xatosida ham 201, chunki xabar saqlangan.
- **400** `{"errors": {"email": [{"code": "invalid", "message": "..."}]}}`. `code` bo'yicha frontend o'z tilida xabar chiqaradi, serverda i18n kerak emas.
- **429** `Retry-After` sarlavhasi bilan.
- Throttle (IP bo'yicha, env orqali sozlanadi): `2/min`, `5/hour`; qo'shimcha global `100/day` (Telegram chatini suv bosishdan himoya).

---

## 6. Kontakt oqimi: Telegram xatosi xabarni yo'qotmaydi

```
POST → throttle → honeypot → validatsiya → DB'ga yozish (telegram_status=pending)
     → transaction.on_commit: Telegramga yuborish (timeout 5s)
          ├─ OK    → status=sent, sent_at
          └─ xato  → status=failed, attempts+=1, last_error = faqat xato TURI
     → 201 (har ikkala holatda)
Qayta urinish: `manage.py retry_telegram` (cron/systemd timer, har 5 daqiqa, max 5 urinish)
               va adminda "qayta yuborish" amali.
```

- Bu "outbox" naqshining yengil varianti: **ustun navbat vazifasini bajaradi**, Celery/Redis kerak emas. Trafik kichik, shuning uchun to'g'ri tanlov.
- **Token sizib chiqishidan himoya:** Telegram URL'ida bot token bor (`/bot<TOKEN>/sendMessage`). `requests` xatolari URL'ni matnga qo'shadi. Shuning uchun bazaga/logga **faqat xato klassi va HTTP status** yoziladi. Testda tekshiriladi.
- Telegram matni `html.escape` bilan tozalanadi (yoki parse_mode ishlatilmaydi), uzunligi 4096'dan oshmaydi.
- Throttle keshi barcha gunicorn worker'lar uchun umumiy bo'lishi kerak. Birinchi variant: **DatabaseCache** (qo'shimcha servis yo'q). Kerak bo'lsa Redis'ga o'tiladi.
- Reverse proxy ortida haqiqiy IP: Caddy `X-Forwarded-For` qo'yadi, Django/DRF'da `NUM_PROXIES=1`. Noto'g'ri sozlansa, hamma bitta IP bo'lib qoladi yoki IP soxtalashtiriladi. Bu testlanadi.

---

## 7. Xavfsizlik qarorlari

| Mavzu | Qaror |
|---|---|
| Kirish | Faqat siz, faqat Django admin. Ro'yxatdan o'tish va `/api/auth/*` **umuman yo'q** (test bilan tasdiqlanadi). |
| Parol | Django validatorlari + `MinimumLengthValidator(12)`. |
| 2FA (TOTP) | `django-otp` + `OTPAdminSite` + zaxira kodlar (static). Bootstrap: kichik `manage.py create_totp_device` buyrug'i provisioning URI chiqaradi (authenticator ilovasiga qo'shiladi). Muqobil: `django-two-factor-auth` (QR wizard bor, lekin ko'proq ulanish va qo'shimcha ochiq URL'lar). Yakuniy tanlov o'rnatishda mos versiyani tekshirib qilinadi. |
| Login rate limit | `django-axes` (masalan 5 xato → 1 soat blok). **Diqqat:** axes OTP kodini noto'g'ri kiritishni hisoblamasligi mumkin, shuning uchun django-otp'ning o'z throttle'i (`OTP_TOTP_THROTTLE_FACTOR`) yoqiladi va **testda tekshiriladi**. |
| Admin URL | `ADMIN_URL` env'dan (tasodifiy yo'l), `/admin/` → 404. |
| Prod sozlamalar | `DEBUG=False`; `SECRET_KEY` env'dan va **yo'q bo'lsa ishga tushmaydi**; `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` env'dan; `SECURE_SSL_REDIRECT`, HSTS, `SESSION/CSRF_COOKIE_SECURE`, `HTTPONLY`, `SameSite`, `SECURE_PROXY_SSL_HEADER`, `nosniff`, `X_FRAME_OPTIONS=DENY`, referrer policy, CSP (`django-csp`). CI'da `manage.py check --deploy`. |
| CORS | `django-cors-headers`: faqat `CORS_ALLOWED_ORIGINS` (env), faqat GET/POST/OPTIONS, `CORS_ALLOW_CREDENTIALS=False` (API anonim). |
| Maxfiylik | Xom IP saqlanmaydi (B7 tasdiqlansa, HMAC hash). |
| Sirlar | Hammasi env'dan, `.env` git'da yo'q, `.env.example` bor. |
| Docker | Ko'p bosqichli image, root bo'lmagan foydalanuvchi, gunicorn, healthcheck. |

**Oqsoqol AI JWT tajribasi** saytda **case study matni sifatida** ko'rsatiladi (A3-JWT javobingiz asosida). Backend'ning o'zida JWT yo'q.

---

## 8. Snapshot va qayta build

**Maqsad:** API ishlamasa ham sayt ishlashi kerak.

1. `frontend/scripts/build-snapshot.mjs` build oldidan `GET /api/v1/profile|experience|skills|projects` va har bir `projects/{slug}`ni oladi (timeout + qayta urinish).
2. Javob shakli tekshiriladi (zod). Mos kelmasa build **yiqiladi**, jimgina buzuq sayt chiqmaydi.
3. **Rasmlar ham yuklab olinadi** va build ichiga qo'yiladi, URL'lar qayta yoziladi. Aks holda API tushganda rasmlar sinadi (API serveridan berilsa).
4. `src/data/snapshot.json` statik import qilinadi. Brauzer **kontent uchun API'ga bormaydi**. Faqat kontakt formasi API'ga murojaat qiladi.
5. Build vaqtida API ishlamasa: oxirgi commit qilingan `frontend/snapshot/` ishlatiladi (ogohlantirish bilan). Uni `npm run snapshot` yangilaydi, vaqti-vaqti bilan commit qilasiz.
6. API tushganda kontakt formasi tushunarli xato va **zaxira kanal** (Telegram/email havolasi) ko'rsatadi.

**Kontent o'zgargach qayta build (README'da yoziladi):**
1. Adminda tahrirlang va "Published" qiling.
2. Vercel → Deployments → **Redeploy**, yoki `curl -X POST <VERCEL_DEPLOY_HOOK_URL>`.
3. (Ixtiyoriy, B6) adminda "Saytni yangilash" amali shu hook'ni chaqiradi.

> **Amalda (3-bosqich):** shu bo'limdagi 1–6 bandlar `frontend/scripts/build-snapshot.mjs` bilan bajarildi, farqlari [`snapshot.md`](snapshot.md) da: generated fayl alohida (`src/data/generated/`), qo'lda yozilgan fixture buzilmaydi, `--strict` rejimi va rasmlar `public/snapshot-media/` ga tushadi.

SEO uchun marshrutlar snapshot'dan **oldindan render** qilinadi (Vite SPA'ning sust tomonini yopish uchun); alohida kutubxona yoki oddiy postbuild skripti 3-bosqichda tanlanadi.

---

## 9. Texnik tanlovlar (taklif)

| Qatlam | Tanlov | Izoh |
|---|---|---|
| Python / Django | 3.12+ / **5.2 LTS** | LTS: portfolio uchun kam yangilash. Versiyalar o'rnatishda tekshiriladi. |
| API | DRF + `drf-spectacular` (+ sidecar) | |
| Baza | PostgreSQL 16+ | |
| Paketlar | `uv` + `pyproject.toml` | muqobil: `pip` + `requirements.txt` |
| Lint / test | `ruff` + `pytest` + `pytest-django` | |
| Frontend | React + Vite + TypeScript + Tailwind | `react-router`, `react-markdown` (xom HTML o'chirilgan), shriftlar `fontsource` |
| Reverse proxy | **Caddy** (avto-HTTPS) | muqobil nginx + certbot |
| Static | WhiteNoise (admin static), media Caddy orqali | |
| CI | GitHub Actions | |

---

## 10. Bosqichlar va "tayyor" mezonlari

| Bosqich | Mazmun | Tayyor deganda |
|---|---|---|
| **2. Backend** | modellar, admin, API, auth/2FA, seed, testlar | `pytest` yashil: e'lon qilinmagan loyiha list va detail'da yo'q (ichma-ich ham); kontakt validatsiyasi; rate limit; Telegram xatosi; rasm validatsiyasi; `/admin/` 404; sxema `spectacular --fail-on-warn` bilan o'tadi |
| **3. Frontend** | snapshot, sahifalar, i18n, case study | API o'chirilgan holda sayt to'liq ochiladi |
| **4. Kontakt** | forma + Telegram | haqiqiy bot bilan sinov (token'ni siz `.env`ga qo'yasiz) |
| **5. Tekshiruvlar** | xavfsizlik, a11y, SEO, tezlik | `check --deploy` toza; AA kontrast; Lighthouse; klaviatura bilan yurish |
| **6. CI + deploy** | workflow, compose, README | README bo'yicha noldan ko'tarish va zaxiradan tiklash sinaladi |

**CI:** backend (`ruff check`, `ruff format --check`, `makemigrations --check`, `pytest` Postgres servisi bilan, `check --deploy`) va frontend (`eslint`, `tsc --noEmit`, `vite build` fixture snapshot bilan).

**Deploy:** deploy fayllari va README tayyorlanadi, lekin **serverga hech narsa yubormayman va u yerda buyruq ishga tushirmayman**. Buni siz qilasiz yoki alohida, aniq so'raysiz. README'da: Vercel sozlamasi (root `frontend`, env'lar), VPS'da `docker compose -f docker-compose.prod.yml up -d --build`, migratsiya, `pg_dump` zaxira (cron) va tiklash qadamlari.

---

## 11. Taxminlar va xavflar

- **Taxmin:** `status` = loyiha holati (A4). `published` = ko'rinish.
- **Taxmin:** xabarlar throttle uchun DatabaseCache, Celery yo'q. Trafik oshsa Redis qo'shiladi.
- **Xavf:** Vercel **preview** URL'lari CORS ro'yxatida yo'q, shuning uchun preview'da kontakt forma ishlamaydi (faqat prod domen ruxsat etiladi). Kerak bo'lsa regex qo'shamiz.
- **Xavf:** asl topshiriq yo'qligi sababli sahifa bo'limlari va ohang taxminiy. A1 javobi bilan to'g'rilanadi.
- **Xavf:** kontent faktlarisiz case study bo'limlari bo'sh chiqadi. Bu ataylab: uydirma ma'lumotdan bo'sh blok yaxshi.

---

## 12. Tasdiqlash ro'yxati

- [ ] A1–A8 savollarga javob
- [x] Dizayn yo'nalishi: **C — Blueprint**
- [x] Sxema (4-bo'lim) va API (5-bo'lim) ma'qul
- [x] Texnik tanlovlar (9-bo'lim): 2-bosqichda amalda qo'llandi, o'zgarishlar 13-bo'limda
- [x] "2-bosqichni boshla" (A4, A6, A8 tavsiya bo'yicha)

---

## 13. 2-bosqich (backend) davomida kiritilgan o'zgarishlar

Yuqoridagi 4–9-bo'limlar tasdiqlangan loyiha edi. Backend qurilganda quyidagilar **aniqlashtirildi yoki o'zgardi**. Haqiqiy manba: `backend/` kodi va `docs/backend.md`.

### Sxema

| O'zgarish | Sababi |
|---|---|
| `Skill.slug` (unique) qo'shildi; API'da `id` = slug | Frontend `types.ts` ko'nikmani matnli `id` bilan ishlatadi; snapshot barqaror qoladi. |
| `Project.skills` hamma joyda (ro'yxat ham, detail ham) **slug'lar ro'yxati**; 5-bo'limdagi `[{name, category}]` namunasi eskirdi | `types.ts` bilan mos; ko'nikma ma'lumoti alohida `/skills/` dan olinadi. |
| `Project.case_study_reviewed` (default `False`) qo'shildi | Case study matni **siz o'qib tasdiqlamaguningizcha** saytda ko'rinmaydi (uydirma ma'lumot chiqib ketmasin). API `case_study`: `reviewed=False` yoki bo'sh bo'lsa `null`; qaytsa ichida `reviewed: true`. |
| `Project.status` bo'sh bo'lishi mumkin; API'da `null` | A4: haqiqiy holat bilmagan loyihaga uydirma holat yozilmaydi. `is_published` alohida. |
| `Project.is_published` default `False` | Yangi loyiha tasodifan ochiq chiqmasin. |
| `Profile.youtube_url` qo'shildi (migratsiya `0002`) | Foydalanuvchining YouTube kanali saytda aytilishi kerak (2026-12-27). |
| `Skill.category` ga `ai` qo'shildi (migratsiya `0002`) | AI va kontent vositalari (fal.ai, CapCut, InShot, Flow va b.) alohida panelda; dasturlash ko'nikmalaridan farqli dalil chizig'i yo'q. |
| `architecture` JSON validatori | `nodes {id, kind, x, y, label{uz,en}}`, `edges {from, to, label?, bidirectional?}`; id'lar noyob; `kind` ∈ client/api/service/db/external/worker; x,y butun 0–20; ≤30 tugun, ≤60 chiziq. Frontend uni SVG qilib chizadi (A8). |
| `HttpUrlField` | Faqat `http/https` (`javascript:` kabilar rad); admin formasida sxemasiz kiritilsa `https://` qo'shiladi. |
| `Experience.projects` | Loyiha **nomlari** matn ro'yxati (FK emas): ish joyidagi loyiha saytdagi loyiha bo'lmasligi mumkin. |
| `Profile` | `save()` har doim `pk=1`; `delete()` xato beradi; `telegram_username`dan boshidagi `@` olib tashlanadi. |
| `ProjectImage` | Saqlashda rasm qayta kodlanadi (EXIF o'chadi, nom UUID); `width/height` saqlanadi. |

### API va xavfsizlik

- **Throttle** qiymatlari har so'rovda Django sozlamalaridan o'qiladi (env orqali o'zgartiriladi, testda sozlanadi).
- **Haqiqiy IP:** `X-Forwarded-For`ning **oxiridan `NUM_PROXIES`-chisi** olinadi (chapdagi qiymatlar mijoz tomonidan soxtalashtiriladi, shuning uchun ishonilmaydi). Shu funksiya DRF throttle, axes bloklash va `ip_hash` uchun ishlatiladi: bir xil IP hamma joyda.
- **Honeypot** urinishlari kesh orqali sanaladi va log'ga yoziladi; xabar saqlanmaydi.
- **Validatsiya xatosi** shakli `{"errors": {field: [{code, message}]}}`; boshqaruv va bidi belgilar tozalanadi, tozalangach bo'sh qolsa `min_length` kodi qaytadi.
- **Telegram sozlanmagan** bo'lsa xabar `pending` holatda qoladi (`telegram_last_error="not_configured"`, urinishlar sanalmaydi), keyin token qo'yilgach `retry_telegram` yuboradi.
- `GET /api/v1/health/`: `SELECT 1`; 200 `{"status":"ok"}` yoki 503 `{"status":"error"}`; keshlanmaydi, throttle yo'q, HTTPS yo'naltirishdan **mustasno** (Docker healthcheck oddiy HTTP bilan keladi).
- CORS: GET/POST/OPTIONS va faqat `accept`, `content-type` sarlavhalari (API anonim, `authorization` kerak emas).
- Swagger UI skripti alohida URL'da (`SpectacularSwaggerSplitView`), shuning uchun CSP'da `script-src 'self'` **qattiq** qoladi; faqat `/api/docs/`da `style-src 'unsafe-inline'`.
- **Admin kirishi ikki bosqichli** (django-otp 1.8.1 xatti-harakati): 1) login+parol, 2) shundan keyingina OTP qurilma va kod maydonlari chiqadi. Qurilma **aniq tanlanishi shart**; kod tekshiruvida qurilma foydalanuvchining o'ziniki ekani tekshiriladi.
- Axes: 5-xato urinishning o'zi allaqachon bloklaydi (429); blok IP bo'yicha, 1 soat.
- Prod'da `SECRET_KEY` (≥50 belgi, `dev-` bilan boshlanmasin), `ADMIN_URL` ("admin" ko'rinishida bo'lmasin), `ALLOWED_HOSTS`, `DATABASE_URL` bo'lmasa **dastur ishga tushmaydi**.

### Texnik tanlovlar (9-bo'limga tuzatish)

- Paketlar: `uv` o'rniga **pip + `requirements.txt` / `requirements-dev.txt`** (versiyalar qotirilgan).
- Throttle keshi: prod'da `DatabaseCache` (`createcachetable` entrypoint'da avtomatik), dev/test'da locmem.
- Testlar **SQLite**da yuguradi (lokal mashinada Docker va PostgreSQL yo'q edi); `DATABASE_URL` berilsa o'sha bazada, CI'da PostgreSQL servisi bilan yuritiladi.

- **(2026-12-27) Snapshot shartnomasi:** `description` {uz, en} endi frontend snapshot'ning bir qismi (avval ataylab chiqarib tashlangan edi): kichik loyihalarning tushuntirish sahifasi uchun. Yangi model maydoni kerak bo'lmadi, `Project.description_*` allaqachon bor edi.
