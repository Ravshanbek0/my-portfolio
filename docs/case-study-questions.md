# Asosiy loyihalar — case study uchun savollar (QORALAMA)

Asosiy loyihalar: **kitchen**, **Barber**, **youtube-automation** (siz tanlagansiz, 2026-12-25).

> **2026-12-27:** asosiy loyihalar ro'yxati o'zgardi: **Barber o'rniga myCloud**. Barber oddiy loyiha bo'ldi (qoralamasi bazada va shu hujjatda saqlanadi). myCloud uchun qoralama yozildi (`case-studies-draft.md`, **M1**), hali tasdiqlanmagan.


Brief har biri uchun uchta narsa so'raydi: **arxitektura diagrammasi**, **ma'lumot oqimi**, **bitta qiyin backend muammosi va yechimi**. Bularni siz aytasiz, men uydirmayman.
Shuning uchun quyida: (1) kodda **ko'rganim** (qoralama, tasdiqlang yoki tuzating), (2) muammo **nomzodlari** va ularning dalili, (3) **sizdan kerakli** savollar, (4) **"shuni yozmang"** ro'yxati (kod bilan tasdiqlanmagan da'volar).

> Hammasi kodni o'qishdan olingan, ishga tushirib tekshirilmagan. "Kuchli dalil" = kodda aynan shu muammo izohi yoki testi bor. Server IP, kalitlar va `.env` mazmuni bu hujjatda yo'q.

---

## 1. kitchen

**Nima ekani (kodga ko'ra):** ko'p restoranli (multi-tenant) buyurtma boshqaruv platformasi. README yo'q, shuning uchun nomi va maqsadini siz aytasiz.

### Kuzatilgan arxitektura (qoralama)

- **Django 5 + DRF**, to'rt ilova: `accounts` (Restaurant, Profile, StaffInvite, Table, menyu: MenuCategory/Product, Customer, OtpCode), `orders` (Order), `inventory` (Ingredient, RecipeItem, StockMovement), `payments` (Payment + Click/Payme webhook yo'llari).
- **Rollar** (URL'lardan): restoran admini, kassir, oshxona xodimi, afitsant, kuryer, ombor mudiri, platforma egasi; mijoz telefon OTP bilan.
- **Auth:** SimpleJWT (access 12 soat, refresh 14 kun, env bilan o'zgaradi, `ROTATE_REFRESH_TOKENS=False`). Xodimlar **taklif havolasi** orqali (`invites/<token>`, aylantirish/bekor qilish bor). OTP SMS orqali. Throttle: `otp_request 10/soat`, `otp_verify 10/daq`, `staff_login 10/daq`.
- **OpenAPI:** `/api/docs/` (drf-spectacular). **Testlar:** 20+ fayl (multi-tenant, OTP, taklif, token refresh, buyurtma holat o'tishlari, narx butunligi, ombor, to'lov).
- Deploy fayli: `render.yaml`; CI: `.github/`.

### Ma'lumot oqimi (qoralama, **qadamlarni tasdiqlang**)

1. Mijoz/afitsant/kassir buyurtma yuboradi → `Order` yaratiladi (afitsant ilovasi har yuborishda bir martalik `client_token` yuboradi).
2. Buyurtma holatlari: `PLACED → PREPARING → READY → …` (turga qarab: olib ketish / zalda `PICKED_UP` bilan / yetkazib berish kuryer orqali `ACCEPTED → ON_THE_WAY → DELIVERED`).
3. Resept bo'yicha xomashyo hisoblanadi → `Ingredient` zaxirasidan yechiladi, `StockMovement` yoziladi; bekor qilinsa qaytariladi.
4. To'lov: `Payment` yozuvi, `paid_amount` bilan sinxron.

### Qiyin muammo nomzodlari

| # | Nomzod | Kod dalili | Kuchi |
|---|---|---|---|
| K1 | **Parallel buyurtmalarda zaxira minusga tushmasligi.** Xomashyo qatorlari `select_for_update` bilan qulflanadi, tekshiruv va yechish bir tranzaksiyada | `inventory/services.py` izohi aynan shu poygani tasvirlaydi; `test_consume_stock.py` bor | **Kuchli** |
| K2 | **Tarmoq uzilib, tugma ikki marta bosilsa ham bitta buyurtma** (idempotentlik): `client_token` + qisman `UniqueConstraint` (bo'sh bo'lmaganlar uchun) | `orders/models.py` | Kuchli |
| K3 | Ikki kuryer bir vaqtda "Qabul qilish" / ikki kassir bir stolni yopishi: qatorni qulflab holatni qayta o'qish | `orders/views.py` (2 joyda `select_for_update`) | O'rtacha |
| K4 | Buyurtma turi va rolga bog'liq **holat mashinasi** (`OrderTransitionError`, 3 xil o'tish jadvali) | `orders/models.py`, `test_transitions.py` | O'rtacha |
| K5 | Multi-tenant ajratish (restoranlar bir-birining ma'lumotini ko'rmasligi) | `test_multi_tenant.py`, `test_retrieve_authorization.py` | Tekshirish kerak |

**Tavsiyam:** bitta muammo sifatida **K1** (eng aniq va testlangan), K2/K3'ni "qo'shimcha" qator sifatida. Qaror sizniki.

### Sizdan kerak

1. Loyiha nomi, maqsadi (1 qator, uz/en), **sizning rolingiz** (yakka/jamoa), holati (jonli / MVP / demo), yili.
2. Haqiqiy restoranda ishlaydimi? Faqat **rost** raqam bo'lsa yozamiz (restoran soni, buyurtma soni), bo'lmasa yozmaymiz.
3. Zaxira qachon yechiladi: buyurtma berilganda yoki `PREPARING`da? (kodda ikkalasini ajratmadim.)
4. Click/Payme **haqiqatan ulanganmi**? (`orders/views.py` izohida "hali ulanmagan" deyilgan, lekin webhook yo'llari bor.)
5. K1–K5 dan qaysi biri "qiyin muammo"? **Nima uchun** qiyin edi va qanday aniqladingiz (haqiqiy hodisa, yoki oldindan o'ylab chiqdingizmi)?
6. Jonli havola, GitHub (public?), skrinshotlar (sun'iy ma'lumot bilan).

---

## 2. Barber

**Nima ekani (README'dan):** usta bron qilish platformasi, **Telegram Mini App**.

### Kuzatilgan arxitektura (qoralama)

- **Django + DRF + Channels** (Daphne, ASGI) + Redis (channel layer) + PostgreSQL. Ilovalar: `accounts`, `masters` (Salon, MasterProfile, Service, WorkingHours, Discount, Review, SavedMaster), `bookings`, `chat` (Conversation, Message), `adminpanel` (ActivityEvent, statistika, broadcast).
- **Frontend:** React (Vite) mijoz Mini App'i + alohida admin panel. **Telegram bot:** webhook rejimi (`telegram/webhook/`) va `run_bot` buyrug'i.
- **Auth:** Telegram `initData` → **HMAC-SHA256** tekshiruvi (`WebAppData` kaliti, `compare_digest`) → **SimpleJWT** (access 1 kun, refresh 30 kun). Zaxira: telefon OTP (5 urinishdan keyin bloklanadi) va **mehmon (guest) kirishi** (`dev-login`, kod izohiga ko'ra production'da ham ataylab bor).
- **Real-time:** WebSocket (bron yangilanishlari, chat), JWT `?token=` so'rov parametri orqali (`chat/middleware.py`).
- **Vaqtli ishlar:** `/cron/run/` endpoint'i (`X-Cron-Secret` sarlavhasi) tashqi cron xizmati chaqiradi va 4 ta buyruqni ishga tushiradi: tasdiqlash xabarlari, tasdiqlanmaganlarni avto-rad etish, eslatmalar, to'liq to'ldirmagan ustalarni eslatish. Sababi (kod izohi): bepul hostingda scheduler yo'q.

### Ma'lumot oqimi (qoralama, **tasdiqlang**)

1. Mini App ochiladi → `initData` backendga → HMAC tekshiriladi → foydalanuvchi topiladi/yaratiladi → JWT.
2. Mijoz ustani/xizmatni tanlaydi → ish vaqti va band vaqt tekshiriladi → `Booking` yaratiladi.
3. Signal → WebSocket orqali ustaga yangilanish va Telegram bildirishnoma.
4. Tashqi cron `/cron/run/`ni chaqiradi → tasdiqlash/eslatma xabarlari, avto-rad.

### Qiyin muammo nomzodlari

| # | Nomzod | Kod dalili | Kuchi |
|---|---|---|---|
| B1 | **Scheduler'siz muddatli ishlar:** secret bilan himoyalangan HTTP cron endpoint + boshqariladigan buyruqlar | `bookings/views.py:run_cron_jobs`, izoh sabab aytadi | Kuchli |
| B2 | **Telegram Mini App autentifikatsiyasi:** `initData` HMAC → JWT, guest-first oqim (Telegram initData bermasa ham ishlaydi) | `accounts/services.py`, `views.py` | Kuchli |
| B3 | **WebSocket + JWT** (Channels middleware, real-time chat va bron) | `chat/middleware.py`, `consumers.py` | O'rtacha |
| B4 | Band vaqtni aniqlash (slot overlap) | `bookings/views.py:is_slot_taken` | ⚠ **Pastga qarang** |

### Sizdan kerak

1. Rolingiz, holati (jonli? foydalanuvchi bormi?), yili. README'ga ko'ra 2026-06 → 07.
2. Qaysi hostingda (kod izohida Railway, repo'da `render.yaml`)?
3. B1–B3 dan qaysi biri "qiyin muammo" va **nima uchun** (masalan bepul tarifda nima buzilgan edi)?
4. **JWT bo'limi:** brief JWT tajribasini ko'rsatishni so'ragan. Barber'da JWT = `initData` → JWT → REST **va** WebSocket. Mos kelsa, JWT hikoyasini shu loyihada aytamizmi?
5. Jonli havola / Telegram bot havolasi, GitHub (public?), skrinshotlar.

---

## 3. youtube-automation (AI Video Generator Studio)

**Nima ekani (`CLAUDE.md`'dan):** YouTube uchun AI bilan video yaratadigan SaaS. Git repo **emas**, serverga qo'lda ko'chiriladi. (Server tafsilotlari saytga kiritilmaydi.)

### Kuzatilgan arxitektura (qoralama)

- **Django + DRF**, ilovalar: `accounts` (User, `credit_balance`, Plan, ReferralPartner), `videos` (Video, VideoSegment, GenerationJob, Transaction, DirectGeneration, Niche).
- **Auth:** SimpleJWT (register / login / refresh), email tasdiqlash, parol tiklash (maxsus email backend), default ruxsat `IsAuthenticated`.
- **Pipeline** (`videos/services/pipeline.py`, ~1900 qator): bosqichlar `SCRIPT → AUDIO → SUBTITLE → IMAGES → RENDER`, har biri `GenerationJob` bilan kuzatiladi. Servislar: OpenAI (ssenariy, rasm, tahrir), Gemini, TTS, `ffmpeg` (subprocess orqali montaj, sifatga qarab CRF), YouTube.
- **Fon ishlar:** `threading.Thread(daemon=True)` (Celery/broker yo'q).
- **Billing:** `Plan`, `Transaction` (DEBIT/CREDIT/REFUND), video bo'yicha `actual_cost_usd` + `actual_cost_breakdown`, `backfill_actual_cost` buyrug'i.
- **Frontend:** React + Vite.

### Ma'lumot oqimi (qoralama, **tasdiqlang**)

1. Foydalanuvchi video buyurtma beradi → kredit yetarlimi tekshiriladi.
2. Fon oqimi pipeline'ni ishga tushiradi: ssenariy → ovoz → subtitr → rasm/video segmentlar → ffmpeg montaj.
3. Har bir tugagan segment **darhol DB'ga** yoziladi.
4. Bosqich xato bersa: avtomatik qayta urinish (`MAX_AUTO_RETRIES = 2`), tugagan segmentlar qayta yaratilmaydi.
5. Render tugagach haqiqiy xarajat hisoblanadi, kredit yechiladi va `Transaction` yoziladi.

### Qiyin muammo nomzodlari

| # | Nomzod | Kod dalili | Kuchi |
|---|---|---|---|
| Y1 | **Qayta tiklanadigan (resumable) ko'p bosqichli AI pipeline:** xatoda qaytadan boshlamaydi, haqiqiy pulga tushgan segmentlarni **qayta to'lamaydi**, cheksiz aylanmaslik uchun chegara | `pipeline.py` izohlari (30–36, 1174–1177 qatorlar), `GenerationJob`, `retry_count` | **Kuchli** |
| Y2 | **Haqiqiy xarajatni hisoblash** (kredit va USD o'rtasida): `actual_cost_usd` + breakdown | `models.py`, `backfill_actual_cost` | O'rtacha |
| Y3 | Broker'siz fon ishlar (threading) — soddalik va cheklovlar | `pipeline.py` | Faqat qaror sifatida |

### Sizdan kerak

1. Holati: **jonli/foydalanuvchilar bormi**? Rost raqam bo'lsa yozamiz.
2. Rolingiz, yili (kod 2026-08 → 12). Qaysi provayderlar (OpenAI, Gemini, TTS qaysi)?
3. Y1 haqiqatan sizning qiyin muammongizmi? Qanday hodisa sabab bo'ldi (masalan pul behuda ketgani)? Server **qayta ishga tushsa** nima bo'ladi (men restartdan keyingi avtomatik davom etishni tekshirmadim)?
4. Nega Celery o'rniga thread tanladingiz? (sabab sizniki, men taxmin qilmayman.)
5. Havola, skrinshotlar (haqiqiy foydalanuvchi ma'lumotisiz). `loyiha_auditi.pdf`, `mahsulot_taqdimoti.pdf`, `xarajatlar.pdf` papkada bor, ularni **ochmadim**. Saytga qaysilari mumkin?

---

## 4. "Shuni yozmang" ro'yxati (kod bilan tasdiqlanmagan yoki zid)

| Loyiha | Da'vo | Nima uchun |
|---|---|---|
| Barber | "Double-booking'ning oldi olingan" | `is_slot_taken` tekshiruvi **tekshir-keyin-yoz** usulida, Barber backend'ida `select_for_update` yoki DB cheklovi topilmadi. Ikki parallel so'rov teng vaqtni olishi mumkin. |
| Barber | "initData eskirishi/replay'dan himoya" | `auth_date` faqat serializer maydoni, **yangilik tekshiruvi** ko'rinmadi. Faqat "HMAC bilan imzo tekshiriladi" deyish mumkin. |
| youtube-automation | "Kredit hisobi atomik / poygadan himoyalangan" | Yechish `balance = balance - cost; save()` shaklida, qulf, `F()` yoki `atomic` yo'q. Parallel so'rovda ikki marta yechilishi yoki balans minusga tushishi mumkin. |
| youtube-automation | "Testlar bilan qoplangan" | `tests.py` bo'sh (3 qator). |
| kitchen | "Click/Payme ulangan" | Kod izohi "hali ulanmagan" deydi, tasdiqlang. |
| kitchen, Barber | "Refresh token rotation / blacklist" | `ROTATE_REFRESH_TOKENS` o'chiq (kitchen), Barber'da sozlanmagan. |

Bu ro'yxat kamchilik ro'yxati emas, saytda **intervyuda ochilib qolishi mumkin bo'lgan** da'volardan saqlanish uchun. Istasangiz, Barber slot poygasini va youtube-automation kredit yechishini ham tuzatamiz (kichik, aniq o'zgarish), keyin case study'da "atomik" deb yozish rost bo'ladi. Bu alohida ish, ruxsatsiz tegmayman.

---

## 5. JWT haqida

JWT tajribasi **Oqsoqol AI'da emas**, haqiqatan SimpleJWT ishlatilgan loyihalarda ko'rsatiladi. Eng mosi:
- **Barber:** Telegram `initData` HMAC → JWT, REST va **WebSocket**da JWT.
- **kitchen:** rolga bog'liq JWT (admin/kassir/kuryer/...), multi-tenant, OTP + throttle, taklif havolasi.

Qaysi biri JWT hikoyasi bo'ladi, shuni ayting.
