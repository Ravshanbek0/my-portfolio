# Portfolioga tanlangan loyihalar — QORALAMA

> **Nomlar (2026-12-27):** saytda loyiha **Qozon** deb ataladi (slug `qozon`); quyida va boshqa hujjatlarda "kitchen" faqat repo/papka nomi.

Sana: 2026-12-25. Manba: foydalanuvchi tanlovi + papkalardagi kod, README, `CLAUDE.md`, git tarixi.

> **Bu faqat kodda ko'ringan faktlar.** Rol, natija, foydalanuvchi soni, "nima uchun qildim" kabilarni men bilmayman va yozmayman. Ularni siz to'ldirasiz (A2/A3).
> Maxfiy ma'lumotlar (server IP, `.env`, tokenlar, haqiqiy mijoz/bank ma'lumotlari) bu yerga **ko'chirilmagan**.
> "Iz" ustuni: `.claude/` yoki `CLAUDE.md` bor degani Claude Code shu papkada ishlatilganini bildiradi. Kodni Claude yozgan degani emas.

## Tanlangan 8 loyiha

| # | Loyiha | Papka | Kuzatilgan stek | Git / sana | Eslatma |
|---|---|---|---|---|---|
| 1 | **kitchen** | `D:\Frontend\IMSoft\kitchen` | Django + DRF + SimpleJWT + drf-spectacular + **pytest** + PostgreSQL · `frontend/` · `.github/` · `render.yaml` | 8 commit, 2026-12-06 → 22 | README yo'q, nima ekanini siz aytasiz |
| 2 | **Barber** (`barber-bot`) | `D:\Frontend\Barber` | **Telegram Mini App**: Django + DRF + **Channels** (WebSocket) + Redis + SimpleJWT + PostgreSQL · React (Vite) mijoz ilovasi + alohida admin panel | 54 commit, 2026-06-24 → 07-13 | README: Telegram `initData` backendda **HMAC bilan tekshiriladi**, mehmon-birinchi oqim, `render.yaml` |
| 3 | **ChatPlace** | `D:\Frontend\IMSoft\chat-place` | Django + DRF + **Celery + Redis** + SimpleJWT + PostgreSQL + **`anthropic` SDK** + Docker · React + Vite | 10 commit, 2026-06-13 → 18 | README: Instagram izohi → avtomatik DM → CRM (MVP). Git remote yo'q |
| 4 | **Ultimate XI Draft** (`ultimate-team`, papka `futbol_draft`) | `D:\Frontend\futbol_draft` | React + TypeScript + Vite, three.js, zustand, **Firebase** (auth, realtime 1v1 xonalar), testlar (vitest, Firebase rules) | 74 commit, 2026-12-20 → 25 | `CLAUDE.md`: **custom backend yo'q**. Frontend/o'yin mantiqi dalili |
| 5 | **AI Video Generator Studio** (`youtube-automation`) | `D:\Frontend\IMSoft\youtube-automation` | Django + DRF + SimpleJWT + `openai` · `montage.py` (render) · React + Vite · VPS'ga qo'lda deploy | git yo'q, 2026-12-25 | `CLAUDE.md`da production server tafsilotlari bor, **saytga/hujjatga kiritilmaydi** |
| 6 | **myCloud** (ikki repo = bitta loyiha) | `...\Amaliyot\mycloud-main\mycloud-main` va `...\Amaliyot\mycloud-user-main` | **mycloud-main:** React + Vite + Tailwind + i18next, `vercel.json` (faqat frontend). **mycloud-user-main:** React (CRA) + Tailwind + i18next · `backend/`: Django ≥5.2 + DRF + **SimpleJWT** + modeltranslation + drf-spectacular + PostgreSQL + Docker | main: 2 commit (2025-10 → 2026-12); user-main: 16 commit (2025-08 → 2026-12) | README'da "myCloud Frontend devoloper Alyordev". **Backend'ni kim yozgan, sizning rolingiz?** |
| 7 | **Yuk Agregatori** (`yuk-bot`) | `D:\Frontend\Real\yuk-bot` | Django 5 + DRF + SimpleJWT + PostgreSQL · **aiogram 3** bot · **Telethon** scraper · `openai` · React web app · Docker Compose · `.github/` | 22 commit, 2026-12-24 | ⚠ Maxfiylik (pastga qarang). Git remote yo'q |
| 8 | **1C Excel Import** (`1c-mcp`) | `D:\1C\1c-mcp` | **Python desktop ilovasi** (tkinter) · **COM orqali 1C bilan ulanish** (`V83.COMConnector`, pywin32) · Excel o'qish (openpyxl) · PyInstaller `.exe` (15+ versiya) · 1C konfiguratsiya/metadata dump, `.epf` · ~4.6k qator Python | git yo'q, 2026-11-14 → 12-20 | Django/web emas, boshqa tur. `scripts/` ichida "mcp" so'zi uchraydi (MCP orqali 1C bilan ishlagan ko'rinadi), **aniq tekshirmadim**. Bu papkadagi `toy-auction.*` va `final_vo.mp4` alohida video ishi, men ularni 1C loyihaga kiritmadim |

GitHub remote'lari: kitchen, barber-bot, ultimate-team, mycloud-user, mycloud-main (hisob `Ravshanbek0`). **Public/private (2026-12-26, GitHub profilidan ko'rildi):** hammasi `Public`: kitchen, barber-bot, ultimate-team, mycloud-user, mycloud-main (shuningdek oqsoqol-ai, planoraup, CRM-system va boshqalar). GitHub'da **yo'q**: chat-place, yuk-bot, youtube-automation, 1c-mcp. Saytda manba havolasi ko'rsatilsinmi, egasi hal qiladi.

**Git muallifligi (faqat commit tarixi, rol isboti emas):** chat-place 10 commit (hammasi `rnabijonov`), futbol_draft 75 (hammasi `Ravshanbek0`), yuk-bot 22 (hammasi `Ravshanbek0`, lekin bitta kunda: 2026-12-24). youtube-automation va 1c-mcp'da git yo'q.

## Tanlanmaganlar (reja uchun yozib qo'yildi)

`Oqsoqol AI`, `Kafe` (Soul), `mykirim`, `biznes_sayt`, `santexnik-landing`, `taklifnoma`, `Ai/flow-auto-prompter`.
Eslatma: `Kafe` da eng to'liq test va CI dalili bor edi (pytest, Playwright, Nginx, GitHub Actions). Uni ataylab chiqarganingizni so'rab qo'yaman.

## Stek dalili (keyingi "Skills" bo'limi uchun)

Faqat tanlangan 8 loyihada **kodda ko'ringan** narsalar:

| Ko'nikma | Qaysi loyihalarda ko'rindi |
|---|---|
| Python, Django, DRF | kitchen, Barber, ChatPlace, youtube-automation, myCloud, yuk-bot |
| PostgreSQL | kitchen, Barber, ChatPlace, myCloud, yuk-bot |
| Autentifikatsiya: **SimpleJWT** | kitchen, Barber, ChatPlace, youtube-automation, myCloud, yuk-bot |
| Telegram: Mini App + `initData` HMAC; bot (aiogram); userbot (Telethon) | Barber; yuk-bot |
| Celery + Redis (navbat); Channels/WebSocket | ChatPlace; Barber |
| OpenAPI (drf-spectacular) | kitchen, myCloud |
| Test (pytest) | kitchen (boshqalarda backend testlarini tekshirmadim) |
| Docker | ChatPlace, myCloud (backend), yuk-bot |
| LLM API (anthropic, openai) | ChatPlace; youtube-automation, yuk-bot |
| COM/desktop integratsiya (1C) | 1C Excel Import |
| React, TypeScript, Tailwind, i18n | futbol_draft (TS), myCloud, boshqalar |

Bo'lmagan yoki tekshirilmagan: "sessions" bo'yicha alohida dalil izlamadim. CI (GitHub Actions) tanlangan loyihalarda faqat `kitchen/.github` va `yuk-bot/.github` papkalari bor, ichini o'qimadim.

## Muhim ogohlantirishlar

1. **JWT.** Brief JWT tajribasini *Oqsoqol AI* case study'sida ko'rsatishni aytgan edi. Oqsoqol AI endi tanlanmagan (va u JWT emas, DRF `TokenAuthentication` + OTP ishlatgan). JWT tajribasini **haqiqatan SimpleJWT ishlatilgan** loyihada ko'rsatish kerak: kitchen, Barber, ChatPlace, youtube-automation, myCloud yoki yuk-bot. Qaysi birida va nimani qilgansiz (token muddati, refresh/rotation, saqlash joyi, bekor qilish), siz aytasiz.
2. **yuk-bot maxfiyligi.** Uning `CLAUDE.md`si: veb-qism **faqat demo ma'lumot**; telefon, Telegram username, guruh nomi, xom xabar veb-bazaga tushmaydi. Telethon skraperi guruhlardan o'qiydi. Portfolioda faqat arxitektura va demo xarita, haqiqiy guruh/odam ma'lumotsiz ko'rsatiladi.
3. **1C Excel Import.** `companies.json`, `import_data.json`, `bank_struct.txt` va 1C konfiguratsiya dumpi haqiqiy kompaniya yoki bank ma'lumotlarini o'z ichiga olishi mumkin (ularni **ochmadim**). Skrinshot va misollar faqat sun'iy ma'lumot bilan bo'lishi kerak. Mijozning ruxsati va NDA bormi, siz bilasiz.
4. **youtube-automation.** Server IP va tarif tafsilotlari saytda ham, README/diagrammada ham ko'rsatilmaydi.
5. **Ultimate XI Draft** backend dalili emas. U "Fullstack: Python/Django" hero'siga qarama-qarshi tushmasligi uchun "Frontend / real-time (Firebase)" sifatida joylanadi.

## Qaror kutilmoqda

1. ✅ **Asosiy (case study) loyihalar: youtube-automation, kitchen, ~~Barber~~ → myCloud** (tanlandi; Barber o'rniga myCloud, 2026-12-27). Tafsilot va savollar: `case-study-questions.md`.
2. Har bir loyiha uchun A2: rol, 1 qatorli tavsif (uz/en), holat, yil, havolalar, skrinshotlar.
3. JWT tajribasi qaysi loyiha orqali (1-ogohlantirish).
4. myCloud'dagi rolingiz; 1C loyihasi: nomi, kimga/nima uchun, ko'rsatish mumkinmi.
