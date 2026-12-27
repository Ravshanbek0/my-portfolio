# Deploy: Neon (baza) + Render (backend va frontend)

**Holat (2026-12-27):** fayllar tayyor (`render.yaml`, `backend/Dockerfile`, `.gitignore`, `.gitattributes`), hech narsa deploy qilinmagan. Bu hujjat **egasi qo'lda** bajaradigan qadamlar ro'yxati. Kodni yozgan tomon Render yoki Neon akkauntiga kirmagan va hech qanday sir ko'rmagan.

## Arxitektura

```mermaid
flowchart LR
    B["Brauzer"] -->|"statik fayllar"| F["Render Static Site<br/>ravshanbek-portfolio"]
    B -->|"faqat kontakt formasi<br/>(POST /api/v1/contact/)"| A["Render Web Service (Docker)<br/>ravshanbek-api"]
    A -->|"SQL, sslmode=require"| N[("Neon PostgreSQL")]
    A -->|"xabar"| T["Telegram bot"]
    F -. "build vaqtida bir marta:<br/>GET /api/v1/*" .-> A
```

Sayt kontentni **build vaqtida** API'dan oladi (snapshot), shuning uchun backend uxlab yotgan bo'lsa ham sayt ochiladi. Faqat kontakt formasi API'ga boradi.

## Soat limiti: muhim qaror (KEEPALIVE)

Render bepul tarifi: **har bir workspace'ga oyiga 750 soat**, hamma bepul web servis uchun **umumiy**. Soatlar tugasa Render workspace'dagi **barcha** bepul web servislarni oy oxirigacha to'xtatadi (manba: [Render: Deploy for Free](https://render.com/docs/free)).

- Backend 24/7 tirik tursa (`KEEPALIVE=1`), u bir o'zi oyiga 672 dan 744 soatgacha yeydi. Workspace'dagi boshqa bepul servislar (barber-api, chatplace, lfm-api va h.k.) uyg'oq turgan soatlari ustiga qo'shiladi va limit oy oxirigacha yetmaydi: **boshqa loyihalaringiz ham o'chadi**.
- Shuning uchun `render.yaml`da **`KEEPALIVE=0`**. Backend 15 daqiqa so'rovsiz qolsa uxlaydi, keyingi so'rovda ~1 daqiqada uyg'onadi. Saytning o'zi buni sezmaydi (statik), faqat uxlab yotgan paytdagi **birinchi kontakt xabari** sekin ketadi (saytdagi "bepul server" izohi shuni aytadi).
- 24/7 kerak bo'lsa: backendni pullik tarifga (Starter) o'tkazing yoki portfolio'ni alohida workspace'ga qo'ying, so'ng `KEEPALIVE=1`.
- Hozirgi sarfni ko'rish: Render Dashboard → Billing → "Monthly Included Usage".

## Qadamlar

### 0. Oldindan kerak bo'ladigan narsalar

- GitHub akkaunti va **bo'sh repo** (private tavsiya; Render private repoga GitHub orqali ruxsat oladi).
- Neon akkaunti, Render akkaunti (ikkalasi allaqachon bor).
- Telegram: bot tokeni (@BotFather) va chat ID. Ixtiyoriy, keyinroq ham qo'shish mumkin.

### 1. Neon: baza yaratish

1. Neon Console → **New project**. Region: **AWS Europe (Frankfurt)** (Render regioni ham `frankfurt`, kechikish kam bo'ladi). Baza nomi: `portfolio`.
2. **Connect** oynasida **"Connection pooling" o'chiq** bo'lsin (host nomida `-pooler` bo'lmasin) va satrni nusxalang: `postgresql://...neon.tech/portfolio?sslmode=require`. Django o'zi ulanishni saqlaydi, pooler kerak emas.
3. Bu satr **parol**. Chatga, repoga, hujjatga yozmang.

Neon bepul rejimda baza 5 daqiqa so'rovsiz qolsa uxlaydi; birinchi so'rov bir necha yuz millisekund sekin bo'ladi. Django ulanishni qayta tiklashga sozlangan (`CONN_HEALTH_CHECKS`).

### 2. Lokalda bazani tayyorlash (Render bepul tarifida shell yo'q)

Render bepul web servisida shell ham, bir martalik buyruq ham yo'q ([manba](https://render.com/docs/free)), shuning uchun jadvallar, kontent va admin'ni **o'z kompyuteringizdan** Neon'ga qarshi yaratasiz. PowerShell:

```powershell
cd D:\Frontend\Amaliyot\portfolio-sayt\backend
$env:DATABASE_URL = Read-Host "Neon DATABASE_URL"
```

Satrni qo'ying va Enter bosing (`Read-Host` qiymatni buyruq tarixiga yozmaydi). Keyin:

```powershell
.venv\Scripts\python manage.py migrate
```

```powershell
.venv\Scripts\python manage.py createcachetable
```

```powershell
.venv\Scripts\python manage.py seed_portfolio
```

```powershell
.venv\Scripts\python manage.py createsuperuser
```

```powershell
.venv\Scripts\python manage.py create_totp_device <username> --backup-codes 8
```

`createsuperuser` parolni o'zingiz yozasiz (kamida 12 belgi). `create_totp_device` authenticator uchun kalit va zaxira kodlarni **bir marta** ko'rsatadi: ularni xavfsiz joyga saqlang. Oxirida **albatta**:

```powershell
Remove-Item Env:DATABASE_URL
```

> Nega oxirgi qator muhim: `DATABASE_URL` o'rnatilgan terminalda lokal `runserver` ishga tushirsangiz, u **productiondagi bazaga** yozadi.

`seed_portfolio` faqat yo'q yozuvlarni yaratadi. Uch asosiy loyihaning case study'si seed'da `reviewed: true` bilan keladi (egasi 2026-12-27 da tasdiqlagan), shuning uchun API ularni darhol beradi.

### 3. Kodni GitHub'ga yuklash

**Bajarildi (2026-12-27):** kod `https://github.com/Ravshanbek0/my-portfolio` (`main`) ga yuklangan. Repo **ochiq (public)**, shuning uchun uchta ichki ish yozuvi (`docs/projects-inventory.md`, `docs/case-study-questions.md`, `docs/case-studies-draft.md`: lokal `D:\` yo'llar va private repolar tafsilotlari) ataylab **yuklanmagan**, ular lokalda `untracked` turadi. Keyingi o'zgarishlarda `git add .` ularni qo'shib yuboradi: avval `git status` ni ko'ring.

Keyingi o'zgarishlarni yuborish (PowerShell):

```powershell
git add -A
git status
git commit -m "Nima o'zgardi"
git push
```

`git status` ro'yxatida **`.env`, `db.sqlite3`, `.venv/`, `node_modules/`** va yuqoridagi uchta ichki hujjat bo'lmasligi kerak.

### 4. Render: Blueprint orqali ikkala servisni yaratish

1. Render Dashboard → **New → Blueprint** → GitHub repoingizni tanlang. Render ildizdagi `render.yaml`ni o'qiydi va ikki servis ko'rsatadi: `ravshanbek-api` (Docker) va `ravshanbek-portfolio` (Static Site).
2. `sync: false` bo'lgan qiymatlarni so'raydi. Ularni **shu yerda** kiriting:

| O'zgaruvchi | Nima yozasiz |
|---|---|
| `SECRET_KEY` | kamida 50 belgi: `python -c "import secrets; print(secrets.token_urlsafe(64))"` natijasi |
| `ADMIN_URL` | tasodifiy admin yo'li, masalan `manage-x7q2k9` (`admin` qabul qilinmaydi). Eslab qoling |
| `DATABASE_URL` | 1-qadamdagi Neon satri (`?sslmode=require` bilan, pooler'siz) |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | o'z qiymatlaringiz. Hozir yo'q bo'lsa bo'sh qoldiring: xabarlar bazada saqlanadi, Telegramga keyin ulanadi |

3. **Apply** bosing. Backend Docker image'ni quradi (taxminan 3–6 daqiqa), frontend esa build bo'ladi.

**Kutilgan holat:** frontend build birinchi urinishda **yiqilishi mumkin**: build paytida backend hali uyg'onmagan bo'ladi. Bu xato emas, `SNAPSHOT_STRICT=1` ataylab shunday qiladi (aks holda sayt jimgina eski/fixture kontent bilan chiqib ketardi). Hal qilish: brauzerda `https://<api-manzil>/healthz` ni oching (`ok` chiqsin), keyin frontend servisda **Manual Deploy → Deploy latest commit**.

### 5. Haqiqiy manzillarni tekshirish (muhim)

`render.yaml`da manzillar servis nomidan olingan: `https://ravshanbek-api.onrender.com` va `https://ravshanbek-portfolio.onrender.com`. Nom band bo'lsa Render oxiriga tasodifiy qo'shimcha qo'yadi. Dashboard'da har servisning **haqiqiy** URL'ini ko'ring. Farq qilsa:

- `ravshanbek-api` → Environment → `CORS_ALLOWED_ORIGINS` = frontendning haqiqiy manzili (`https://...`, oxirida `/` siz);
- `ravshanbek-portfolio` → Environment → `VITE_API_BASE_URL` = backendning haqiqiy manzili, so'ng **Manual Deploy → Clear build cache & deploy** (Vite o'zgaruvchisi build vaqtida kiradi).

`ALLOWED_HOSTS` avtomatik (servisning o'z manzilidan olinadi), unga tegmaysiz.

### 6. Tekshiruv ro'yxati

- [ ] `https://<api>/healthz` → `ok`
- [ ] `https://<api>/api/v1/health/` → `{"status":"ok"}` (bazaga ulanish ishlayapti)
- [ ] `https://<api>/api/v1/projects/` → 8 ta loyiha; `https://<api>/api/docs/` → Swagger ochiladi
- [ ] `https://<api>/admin/` → **404** (admin faqat `ADMIN_URL` yo'lida)
- [ ] `https://<api>/<ADMIN_URL>/` → login, parol, keyin authenticator kodi
- [ ] Frontend ochiladi, 3 ta case study ko'rinadi, sariq belgilar yo'q, `/uz/cv` va to'g'ridan-to'g'ri `/uz/projects/qozon` ochiladi (SPA qayta yo'naltirish ishlayapti)
- [ ] Kontakt formasi: test xabar yuboring → adminda **Contact messages**da ko'rinadi (va Telegram ulangan bo'lsa u yerga ham keladi). Backend uxlab yotgan bo'lsa birinchi urinish ~1 daqiqa olishi mumkin

### 7. Keyingi ish tartibi

- **Kontentni adminda o'zgartirsangiz** sayt o'zi yangilanmaydi: frontend servisda **Manual Deploy** kerak (yoki Render'ning Deploy Hook havolasi).
- **Kod o'zgarsa:** `git push` → Render ikkala servisni o'zi qayta quradi (`autoDeployTrigger: commit`).
- **Telegramni keyin ulash:** `ravshanbek-api` → Environment → `TELEGRAM_BOT_TOKEN` va `TELEGRAM_CHAT_ID` qo'shing.

## Bepul tarif cheklovlari (bilib turing)

| Cheklov | Oqibati |
|---|---|
| Fayl tizimi vaqtinchalik | Adminda yuklangan rasmlar qayta ishga tushganda yo'qoladi. Screenshotlar `frontend/src/assets/projects/` da (build'ga kiradi), adminda rasm yuklamang |
| Cron yo'q | `retry_telegram` har 5 daqiqada avtomatik ishlamaydi. Telegram xato bergan xabarlar adminda (Contact messages ro'yxati) **"Resend to Telegram"** amali bilan qayta yuboriladi |
| Shell / one-off job yo'q | Boshqaruv buyruqlari (`seed_portfolio --update`, `createsuperuser`) 2-qadamdagidek lokaldan, `DATABASE_URL` bilan ishlatiladi |
| Uxlash (15 daqiqa) | Birinchi API so'rovi ~1 daqiqa, sayt statik, shuning uchun ta'sir qilmaydi |
| Neon bepul rejimi | Baza 5 daqiqada uxlaydi (birinchi so'rov sekinroq). Zaxira/tiklash imkoniyatlari tarifga bog'liq: muhim o'zgarishdan oldin `pg_dump` qiling |

## Tekshirilgan va tekshirilmagan

**Lokal tekshirilgan (2026-12-27):**
- Backend testlarining hammasi (194) **PostgreSQL 16** ustida o'tdi (avval faqat SQLite).
- `config.settings.prod` bilan haqiqiy Postgres'da: `migrate`, `createcachetable`, `seed_portfolio`, `check --deploy` toza; `/healthz` 200, `/api/v1/health/` ok, `/admin/` 404, uchala asosiy case study API'da `reviewed: true`.
- Frontend `SNAPSHOT_STRICT=1` bilan shu API'dan quriladi (`source: api`) va brauzerda qoralama belgilarsiz ochiladi.
- `render.yaml` YAML sifatida o'qiladi, ichida sir yo'q.

**Tekshirilmagan (birinchi deploy'da ko'rinadi):**
- **Docker image Python 3.12 bilan lokal qurilmagan** (`python:3.12-slim` mashinada yo'q edi, yuklab olinmadi). Kutubxonalar o'rnatilishi va `collectstatic` shu image'da Render'da birinchi marta bajariladi.
- `render.yaml` Render'ning rasmiy sxemasi bilan avtomatik tekshirilmagan (sxemani yuklab olish bloklandi). Maydon nomlari [Blueprint YAML Reference](https://render.com/docs/blueprint-spec) dan qo'lda solishtirilgan. Render Blueprint o'qiyolmasa, xato matnida qaysi maydon ekani yoziladi.
- `NUM_PROXIES=1`: Render proksi zanjirida mijoz IP'si oxirgi `X-Forwarded-For` elementi bo'lishi mo'ljallangan. Bu Render hujjatida aniq yozilmagan. Noto'g'ri bo'lsa xavfli oqibati yo'q (IP soxtalashtirib bo'lmaydi), faqat throttle va admin bloklash hamma uchun umumiy hisoblanishi mumkin. Deploy'dan keyin ikki xil tarmoqdan (Wi-Fi va mobil internet) kontakt yuborib ko'ring: ikkinchisi `429` bersa, qiymat noto'g'ri.
- Statik sayt uchun `Content-Security-Policy` sarlavhasi qo'yilmagan (5-bosqich, xavfsizlik); hozircha `nosniff`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy` bor.
- Prerender/SEO (5-bosqich) hali yo'q: sayt SPA, qidiruv robotlari JS bajarishi kerak.
- Render Blueprint yaratishda to'lov kartasi so'ralishi mumkin. So'ralsa: servislarni qo'lda yarating (New → Web Service → Docker, Root Directory `backend`, Plan Free; New → Static Site, Root Directory `frontend`, Build `npm ci && npm run build`, Publish `dist`) va `render.yaml`dagi env qiymatlarini shu yerga kiriting.
