# Case study qoralamalari: K1, B2, Y1

Sana: 2026-12-25. Tanlovingiz: **kitchen → K1** (zaxira poygasi), **Barber → B2** (initData → JWT), **youtube-automation → Y1** (resume pipeline). Rol: **uchalasida asosiy dasturchi** (sizning so'zingiz).

> **2026-12-27:** asosiy loyihalar ro'yxati o'zgardi: **Barber o'rniga myCloud**. Barber oddiy loyiha bo'ldi (qoralamasi bazada va shu hujjatda saqlanadi). myCloud uchun qoralama yozildi (`case-studies-draft.md`, **M1**), hali tasdiqlanmagan.


> **Bu qoralama.** Har bir fakt kodni o'qishdan olingan va yonida manba ko'rsatilgan. Sayt/seed'ga **faqat siz tasdiqlagandan keyin** kiradi.
> `[SIZ TO'LDIRING]` joylarini men yozmayman: nega qiyin edi, qanday topdingiz, natija, raqamlar.
> `⚠ Tasdiqlang` = kod bilan to'liq tasdiqlay olmagan yoki ehtiyot bo'lish kerak bo'lgan joy.
> Diagramma formati (A8) hali tanlanmagan. Quyida har biri **tugun/qirra ro'yxati** (JSON formatga bevosita o'tadi) va oddiy sxema bilan berilgan.

---

## K1 — kitchen: parallel buyurtmalarda xomashyo zaxirasi poygasi

**Bir jumlada (qoralama):** Restoran buyurtma platformasida oshxona taomni tayyorlashni boshlagan lahzada resept bo'yicha xomashyo ombordan yechiladi. Ikki parallel buyurtma bir xil xomashyodan foydalansa ham zaxira minusga tushmasligi uchun yechish qator qulfi ostida, bitta tranzaksiyada bajariladi.

### Arxitektura (kuzatilgan)

```
Mijoz ilovasi / Kassa (POS) / Afitsant ──► DRF API (JWT + rolga bog'liq ruxsat)
                                                │
                                         Order.advance()   ← holat mashinasi
                                                │ (PREPARING)
                                  inventory.services.consume_stock_for_order
                                                │
                              PostgreSQL: Ingredient · RecipeItem · StockMovement
```

Tugunlar: `client` (mijoz/kassa/afitsant ilovalari), `api` (Django + DRF, SimpleJWT), `orders` (Order, holat mashinasi), `inventory` (xizmat funksiyalari), `db` (Ingredient, RecipeItem, StockMovement).
Qirralar: `client→api`, `api→orders`, `orders→inventory` ("PREPARING'da"), `inventory→db` ("qator qulfi + atomik yangilash").

### Ma'lumot oqimi (kuzatilgan)

1. Oshxona xodimi buyurtmani **"Tayyorlanmoqda" (PREPARING)** holatiga o'tkazadi. Zaxira aynan shu lahzada yechiladi (`orders/models.py:243-250`).
2. `Order.advance()` o'tish ruxsatini tekshiradi: buyurtma turi (olib ketish / zalda / yetkazib berish) va rol bo'yicha (`:182-226`).
3. **Bitta DB tranzaksiya** ichida: buyurtma holati saqlanadi, keyin `consume_stock_for_order` chaqiriladi (`:240-250`).
4. Buyurtmadagi har bir taomning resepti (`RecipeItem`) bo'yicha kerakli xomashyo miqdori jamlanadi (`inventory/services.py:47-50`).
5. Kerakli `Ingredient` qatorlari **`select_for_update()` bilan qulflanadi**: shu xomashyoni yechmoqchi bo'lgan boshqa parallel buyurtma kutadi (`:56`).
6. Qulf ichida zaxira yetarlimi tekshiriladi. Yetmasa `OrderTransitionError` (409) ko'tariladi va **butun tranzaksiya, holat o'zgarishi ham, ortga qaytadi** (`:57-64`, `models.py:237-239` izohi).
7. Yetsa: zaxira `F()` ifodasi bilan kamaytiriladi va har o'zgarish `StockMovement` jurnaliga (`reason=SALE`) yoziladi (`:66-78`).
8. Bekor qilinsa (tayyorlash boshlangan bo'lsa): jurnal bo'yicha shu qulf ostida qaytariladi (`reason=CANCELLED`); `PLACED` bosqichida bekor qilinsa hech narsa qaytarilmaydi, chunki hech narsa yechilmagan (`:81-109`).

### Qiyin muammo va yechim (qoralama)

- **Muammo (kod izohidan):** ikki buyurtma bir vaqtda bir xil xomashyoni tekshirsa, ikkalasi ham "yetarli" deb o'ylab zaxirani yechadi va u **sezilmay minusga tushadi** (check-then-act poygasi) (`:53-55`).
- **Yechim:** (a) tekshirish va yechish bitta tranzaksiyada; (b) xomashyo qatorlariga `select_for_update`; (c) atomik `F()` yangilash; (d) har o'zgarish `StockMovement` jurnalida, bekor qilishda shu jurnal bo'yicha qaytarish; (e) yetarli bo'lmasa holat o'tishi **butunlay** bekor ("stop-list").
- **Ongli kelishuv (kodda yozilgan):** resepti yo'q taomlar jim o'tkaziladi, chunki ombor hali to'liq sozlanmagan bo'lishi mumkin va bu buyurtma oqimini to'xtatmasligi kerak (`:17-21`).

`[SIZ TO'LDIRING]`: nega bu qiyin edi, bu muammoni qanday topdingiz (haqiqiy hodisami yoki oldindan o'ylab chiqdingizmi)? Natija (faqat rost raqam bo'lsa)?

### ⚠ Tasdiqlang / ehtiyot bo'ling

- **Testlar poygani sinamaydi.** 8 ta test bor (yechish, jurnal, resept yo'q → no-op, yetarli emas → bloklaydi va zaxiraga tegmaydi, bekor qilish qaytaradi, `PLACED` bekor → tegmaydi), lekin parallel (thread/`TransactionTestCase`) test yo'q. "Poyga testlar bilan isbotlangan" demang. "Qulf bilan himoyalangan, funksional testlar bor" deyish rost.
- `select_for_update` faqat qator qulfini qo'llab-quvvatlaydigan bazada (PostgreSQL) ishlaydi; SQLite'da u **e'tiborsiz qoldiriladi**. Production'da PostgreSQL ekanini tasdiqlang.
- Qulflar `pk__in` bo'yicha `order_by`siz olinadi. Teran savolda "qulf tartibi/deadlock" chiqishi mumkin, javobini oldindan o'ylab qo'ying.
- `Click/Payme` hali ulanmagan (kod izohi, `models.py:261`). Bu case study'ga kirmaydi, lekin to'lov haqida gapirmang.

---

## B2 — Barber: Telegram `initData` → JWT

**Bir jumlada (qoralama):** Telegram Mini App'ida login/parol yo'q, shaxsni Telegram yuboradigan imzolangan `initData` orqali backend o'zi tekshiradi (HMAC-SHA256), foydalanuvchini mehmon sifatida yaratadi va SimpleJWT beradi. Telegram `initData` bermagan holatlar uchun alohida mehmon oqimi bor.

### Arxitektura (kuzatilgan)

```
Telegram (Mini App WebView) ──initData──► React Mini App
        │                                       │ POST .../telegram/webapp/
        │                                       ▼
        │                            parse_telegram_init_data (HMAC)
        │                                       ▼
        │                       get_or_create_telegram_user (mehmon)
        │                                       ▼
        │                              SimpleJWT: access 1 kun / refresh 30 kun
        │                                       ▼
        └────────────────────────  REST (Authorization)  +  WebSocket (?token=)
Zaxira yo'llar: dev-login (tasodifiy client_id → alohida mehmon) · telefon OTP
```

Tugunlar: `telegram`, `miniapp` (React/Vite), `auth` (Django + DRF), `jwt` (SimpleJWT), `ws` (Channels + `JWTAuthMiddleware`), `db`.
Qirralar: `telegram→miniapp` ("initData"), `miniapp→auth` ("initData"), `auth→jwt`, `jwt→miniapp`, `miniapp→api` ("Bearer"), `miniapp→ws` ("?token=").

### Ma'lumot oqimi (kuzatilgan)

1. Mini App Telegram ichida ochiladi, Telegram **imzolangan `initData`** satrini beradi.
2. Frontend uni `telegram/webapp/` ga yuboradi (`accounts/urls.py`, `views.py:116`).
3. Backend `hash`ni ajratadi, qolgan juftliklarni kalit bo'yicha saralab `data_check_string` yasaydi (`services.py:133-139`).
4. `secret = HMAC_SHA256("WebAppData", bot_token)`; `calc = HMAC_SHA256(secret, data_check_string)`; **`hmac.compare_digest`** bilan solishtiriladi (`:140-143`). Mos kelmasa rad.
5. Mos kelsa foydalanuvchi topiladi yoki yangi **mehmon** (`is_registered=False`) yaratiladi (`views.py:139-141`).
6. `RefreshToken.for_user` → access + refresh qaytadi (`views.py:32-34`); muddatlar: access 1 kun, refresh 30 kun (`settings.py`).
7. REST so'rovlarida JWT sarlavhada; **WebSocket**'da `?token=` parametri, `chat/middleware.py` tokenni `AccessToken` bilan tekshirib `scope["user"]`ni to'ldiradi.
8. Bron qilish yoki "usta bo'lish" uchun mehmon telefonni **OTP** bilan tasdiqlaydi (5 urinishdan keyin kod bekor, `services.py:101-105`).
9. **Zaxira yo'l** (`dev-login`): `initData` bo'lmasa (ilova Telegramdan tashqarida ochilsa yoki ba'zi Desktop versiyalari bermasa) frontend bir marta tasodifiy `client_id` yaratib saqlaydi; backend uning **SHA-256 hash'i** bo'yicha alohida mehmon yaratadi/topadi (`views.py:155-193`).

### Qiyin muammo va yechim (qoralama, kod izohlaridan)

- **Muammo:** ilova ichida login yo'q, shaxs ishonchli tekshirilishi kerak; `initData` har doim ham kelmaydi, "o'lik xato ekrani" yomon; mehmonlar **bir-biriga aralashmasligi** va sahifa qayta yuklanganda **progressi yo'qolmasligi** kerak. Izohda ikkala xato ham oldin bo'lgani yozilgan: hamma bitta umumiy "Mehmon"ga yig'ilgan edi, keyin mehmon telefon bo'yicha qidirilgani sabab telefon tasdiqlangach keyingi qayta yuklashda yangi bo'sh mehmon yaratilib, yangi yutuqlari "o'chib" qolgan (`views.py:163-181`).
- **Yechim:** (a) Telegram spetsifikatsiyasi bo'yicha HMAC-SHA256 + `compare_digest`; (b) mehmon-birinchi (guest-first): ro'yxatdan o'tish faqat bron/usta bo'lishda, telefon OTP bilan; (c) zaxira mehmon **mijoz da'vo qilgan Telegram id** bo'yicha emas (soxtalashtirish xavfi), balki **tasodifiy `client_id` hash'i** bo'yicha, ya'ni qurilma bo'yicha barqaror, telefon o'zgarsa ham saqlanadi; (d) bir xil JWT REST va WebSocket'da; (e) yetim mehmonlarni tozalash buyrug'i (`cleanup_orphan_guests`).

`[SIZ TO'LDIRING]`: yuqoridagi "hamma bitta Mehmonga yig'ilgan" va "qayta yuklashda progress yo'qolgan" hodisalari haqiqatan bo'lganmi, qanday topdingiz? Foydalanuvchilar soni (rost bo'lsa)?

### ⚠ Tasdiqlang / ehtiyot bo'ling

- **Fail-open:** `TELEGRAM_BOT_TOKEN` bo'sh bo'lsa imzo tekshiruvi **butunlay o'tkazib yuboriladi** ("dev uchun", `services.py:123-124, 136`) va `initData` ichidagi `user` shunchaki o'qiladi. Production'da token bo'lsa muammo yo'q (`render.yaml` uni secret sifatida e'lon qiladi), lekin sozlama noto'g'ri bo'lsa, istalgan odam har qanday Telegram foydalanuvchisi nomidan kira oladi. **Tasdiqlang:** production'da token o'rnatilganmi? Case study'da "token sozlanganda HMAC majburiy" deb to'g'ri yozamiz.
- **Eskirish tekshiruvi yo'q:** `auth_date` backend'da yangilikka tekshirilmaydi. "Replay'dan himoya" demang.
- `dev-login` production'da **ataylab ochiq** (izoh: faqat Telegram bot orqali tarqatiladi). U da'vo qilingan Telegram id'ga ishonmaydi, bu yaxshi qaror, lekin "Telegram'siz kirib bo'lmaydi" demang.
- Refresh token **rotation yo'q**; WebSocket tokeni URL'da (`?token=`) va loglarda ko'rinishi mumkin. "JWT'ni qanday saqlaysiz?" savoliga tayyor bo'ling.
- Bu case study **JWT hikoyasi** bo'ladi (brief so'ragan).

---

## Y1 — youtube-automation: qayta tiklanadigan (resumable) AI pipeline

**Bir jumlada (qoralama):** AI bilan video yaratish ko'p bosqichli va har bosqich haqiqiy pul sarflaydigan tashqi API'larga tayanadi. Xato bo'lsa pipeline boshidan boshlamaydi: tugagan natijalar DB'dan o'qilib faqat yetishmayotgan qism qayta bajariladi, urinishlar soni cheklangan.

### Arxitektura (kuzatilgan)

```
React ──► DRF (SimpleJWT, IsAuthenticated) ──► Video / VideoSegment / GenerationJob (DB)
                                                   │ fon oqimi (threading, daemon)
                                                   ▼
            pipeline: SCRIPT ─► AUDIO ─► SUBTITLE ─► IMAGES/VIDEO (segmentlar) ─► RENDER
                         │        │                        │                         │
                      OpenAI     TTS               OpenAI / Gemini / rasm-video      ffmpeg
                                                   API'lari                       (subprocess)
                          natijalar: audio_url · subtitle_url · segment.image_url/video_url (DB)
```

Tugunlar: `client`, `api` (Django + DRF), `db`, `worker` (daemon thread), `llm` (OpenAI), `tts`, `media-ai` (rasm/video API'lari), `ffmpeg`, `storage` (media fayllar).
Qirralar: `client→api`, `api→db`, `api→worker`, `worker→llm/tts/media-ai`, `worker→ffmpeg`, `worker→db` ("har bosqich natijasi + GenerationJob").

### Ma'lumot oqimi (kuzatilgan)

1. Foydalanuvchi video buyurtma beradi, kredit yetarliligi tekshiriladi (`videos/views.py`).
2. `start_full_auto_pipeline` **fon oqimi** ochadi (`pipeline.py:70-82`).
3. Bosqichlar ketma-ket: ssenariy → ovoz (segment-ma-segment TTS) → subtitr → har segment uchun rasm/video → ffmpeg montaj. Har bosqich `GenerationJob` (PENDING/RUNNING/DONE/FAILED, xato matni, vaqtlari) bilan kuzatiladi (`_start_job`, `_finish_job`).
4. **Har bir tugagan rasm/video darhol DB'ga yoziladi** (`on_complete` callback): jarayon o'rtada uzilsa ham haqiqiy pulga tushgan natija yo'qolmaydi (`:1174-1181`).
5. Bosqich xato bersa `_fail_video`: agar `retry_count < MAX_AUTO_RETRIES (2)` bo'lsa `retry_count` DB'da oshiriladi va **yangi fon oqimida `_resume_pipeline`** ishga tushadi (`:608-619`).
6. `_resume_pipeline`: ssenariy yo'q bo'lsa boshidan; aks holda **DB holatiga qarab** `audio_url` bor bo'lsa TTS o'tkaziladi, `subtitle_url` bor bo'lsa subtitr qayta yozilmaydi, rasm/video bor segmentlar qayta yaratilmaydi, **faqat yetishmayotganlari** yuboriladi (`:645-660`, `:890-915`).
7. Chegara oshsa video `FAILED` bo'ladi (cheksiz aylanmaslik uchun).
8. Montajdan keyin haqiqiy xarajat hisoblanadi (`actual_cost_usd` + `actual_cost_breakdown`).

### Qiyin muammo va yechim (qoralama, kod izohlaridan)

- **Muammo:** pipeline'ning har qadami sekin va pulli; tashqi API'lar xato qiladi (vaqt tugashi, noto'g'ri kalit). Xatoda hammasini qaytadan boshlash foydalanuvchini kutdiradi va **haqiqiy pulni ikki marta sarflaydi** (`pipeline.py:30-35`).
- **Yechim:** (a) har tugagan natija darhol DB'da; (b) xatoda **idempotent davom ettirish**: DB'dagi mavjud natijalarga qarab faqat yetishmayotgan qismni bajarish; (c) avtomatik urinishlar soni cheklangan va DB'da hisoblanadi; (d) `resume=False` yo'lida xatti-harakat resume tushunchasi kiritilishidan oldingi bilan **aynan bir xil** (regressiya xavfini kamaytirish, `:899-901`); (e) bosqichlar `GenerationJob`da ko'rinadi.

`[SIZ TO'LDIRING]`: bu qaror qanday hodisadan keyin paydo bo'ldi (masalan pul behuda ketganmi)? Natija (urinishlar statistikasi, tejalgan summa) faqat rost bo'lsa. Nega Celery o'rniga thread tanladingiz?

### ⚠ Tasdiqlang / ehtiyot bo'ling

- **Server qayta ishga tushsa:** fon oqimi `daemon` va faqat jarayon ichidagi xatolarda qayta urinadi. **Ishga tushganda yarim qolgan videolarni avtomatik davom ettiradigan kod topmadim.** Natijalar DB'da saqlanadi (shuning uchun qo'lda qayta ishga tushirish arzon), lekin "restartdan keyin ham o'zi davom etadi" demang. Tasdiqlang: qanday ishlaydi?
- Avtomatik testlar **yo'q** (`tests.py` bo'sh), "testlangan" demang.
- Kredit yechish atomik emas (`balance = balance - cost; save()`). Bu Y1'ga kirmaydi, lekin "kredit/billing ishonchli" deb yozmang.
- Server tafsilotlari (IP, tarif) saytga kirmaydi.

---

## M1 — myCloud: bitta hisob-faktura, bir necha to'lov yo'li, bitta daftar

**Bir jumlada (qoralama):** mijoz kabinetida narx va pul faqat serverda hisoblanadi va o'zgaradi: hisob-faktura balansdan, Click/Payme orqali yoki bank o'tkazmasi bilan to'lanishi mumkin, har bir harakat atomik bajariladi va bitta `Transaction` daftariga yoziladi.

> **Nima uchun bu muammo:** 2026-12-27 da siz "qanday qiyinchilik yuzaga kelishi mumkin, shuni yozib qo'yaver" dedingiz. Shuning uchun muammo **kodda ko'ringan xavf** sifatida yozilgan, boshdan kechirgan voqea sifatida emas. Tasdiqlashdan oldin pastdagi ⚠ ro'yxatni o'qing.

### Arxitektura (kuzatilgan)

```
React kabinet (src/service/api.js)
   │  JWT; 401 bo'lsa BITTA refresh, parallel so'rovlar kutadi
   ▼
Django + DRF + SimpleJWT (rotatsiya + blacklist)
   ├─ catalog/pricing.py   price_config(): narx Plan + OS + qo'shimchalardan; mijoz narxi tashlab yuboriladi
   ├─ orders/services.py   checkout(): bitta tranzaksiya, kupon qatori qulf, hisob-faktura yaratiladi
   └─ billing/services.py  pay_invoice_from_balance / mark_invoice_paid_externally / confirm_pending_deposit
                                │
                                ▼
                    PostgreSQL: Invoice, Transaction (daftar)
Click/Payme ──(hozir demo rejim: imzolangan 30 daqiqalik sessiya)──► mark_invoice_paid_externally
```

### Ma'lumot oqimi (kuzatilgan)

Sayt ma'lumotidagi 7 qadam bilan bir xil (`frontend/src/data/snapshot.json`, `mycloud` → `case_study.data_flow`). Asos: `billing/services.py`, `orders/services.py`, `catalog/pricing.py`, `billing/demo.py`.

### Qiyin muammo va yechim (qoralama, kodga asoslangan)

- **Muammo:** bitta hisob-fakturani 3 yo'l bilan to'lash mumkin va checkout'da tanlangan usul bilan haqiqiy usul farq qilishi mumkin (`_mark_paid` izohi aynan shuni aytadi). Pulga oid holat 4 joyda (balans, hisob-faktura, xizmat, daftar); ular parallel so'rov yoki yarim yo'ldagi xatoda ajralib ketishi mumkin.
- **Yechim (kodda bor):**
  - barcha pul amallari `billing/services.py` da, `@transaction.atomic`;
  - `select_for_update`: hisob-faktura va foydalanuvchi qatori, holat tekshiruvi qulf ostida;
  - 409 (allaqachon to'langan), 402 (mablag' yetmaydi, hech narsa saqlanmaydi);
  - `Transaction.balance_after` faqat balansga tekkan yozuvlarda (kartadan to'lovda `null`) => "kirim − chiqim = balans";
  - DB cheklovlari: `amount > 0`, `(provider, external_id)` noyob (bo'sh `external_id` bundan mustasno);
  - narx har safar serverda qayta hisoblanadi (`DISPLAY_KEYS` tashlab yuboriladi; checkout joriy katalogdan qayta hisoblaydi);
  - testlar: `tests/test_money_flows.py` har oqimdan keyin `assert_ledger_consistent()` ni tekshiradi (balansdan, kartadan, usul almashtirilgan, yetmaydigan balans, ikki marta to'lash, bekor qilingan depozit/buyurtma).

### ⚠ Tasdiqlang / ehtiyot bo'ling

1. **Siz shaxsan nimani yozdingiz?** Bu bo'lim billing/checkout/narx qismi sizniki ekanini taxmin qiladi. Rol "Fullstack dasturchi" (sizning so'zingiz); `mycloud-main` README'sida boshqa ism bor (inventarizatsiyada qayd etilgan). Faqat o'zingiz yozgan qismni qoldiring.
2. **Parallel poyga testlanmagan.** Testlar SQLite'da ketma-ket ishlaydi; SQLite `select_for_update` ni e'tiborsiz qoldiradi va thread/`TransactionTestCase` testi yo'q. Sayt matni "qulflanadi" deydi (kodda bor), "parallel sinalgan" demaydi. PostgreSQL'da parallel sinov o'tkazilmagan.
3. **To'lov demo rejimda.** Haqiqiy Click/Payme callback'lari (BE-01) yo'q. Diagrammada "(demo rejim)" yozilgan; "pul qabul qiladi" deb yozmang.
4. **Test sonini yozmadim:** README 27, audit hujjati 41 ta deydi, kodda 81 ta `test_` funksiya bor. Raqamlar mos kelmaguncha saytga raqam kiritilmaydi.
5. **Havola va case study bir narsa emas.** Sayt kartasidagi havola `mycloud-main-app.vercel.app` (sarlavha: "MyCloud — hosting, VPS va bulutli xizmatlar") **marketing sayti** (`mycloud-main`). Case study esa **mijoz kabineti backend'i** (`mycloud-user`) haqida; u alohida joylashtirilmagan bo'lishi mumkin. O'quvchi havolada billing'ni ko'rmaydi.
6. **Qulf tartibi:** `create_renewal` xizmat → hisob-faktura → foydalanuvchi, `pay_invoice_from_balance` hisob-faktura → foydalanuvchi: tartib bir xil, lekin deadlock yo'qligi isbotlanmagan, "deadlock'siz" demang.
7. Shaxsiy ma'lumotlar (pasport, JShShIR) va saqlash qonunchiligi (SEC-05) bu case study'ga kirmaydi.

---

## Hammasi uchun umumiy

- **Diagramma formati (A8):** tugun/qirra ro'yxatlarini yozdim, JSON → React SVG variantiga tayyor. Boshqa format tanlasangiz o'zgartiriladi.
- **Rol:** youtube-automation, kitchen va Barber'da "asosiy dasturchi". `myCloud` uchun alohida so'rayman (M1, ⚠ 1) (README'da "Frontend developer Alyordev" yozilgan).
- **Tillar:** matnlarni avval o'zbekcha tasdiqlaymiz, keyin inglizcha tarjima qilaman.
