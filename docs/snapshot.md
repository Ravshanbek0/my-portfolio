# Snapshot: kontent build vaqtida API'dan olinadi

**Maqsad:** API ishlamasa ham sayt ochilsin. Brauzer kontent (loyiha, ko'nikma, tajriba, profil) uchun API'ga **bormaydi**. Kontent build vaqtida `frontend/scripts/build-snapshot.mjs` bilan olinib, bundle ichiga yoziladi. Faqat kontakt formasi API'ga murojaat qiladi.

## Qanday ishlaydi

```mermaid
flowchart TD
    A["npm run build<br/>(prebuild)"] --> B{"API javob beradimi?"}
    B -- "ha, javob kontraktga mos" --> C["src/data/generated/snapshot.json<br/>source: api"]
    B -- "ha, lekin kontraktga MOS EMAS" --> X["BUILD YIQILADI"]
    B -- "yo'q (tarmoq, 5xx, 404)" --> D{"frontend/snapshot/<br/>bormi?"}
    D -- "ha" --> E["source: cache<br/>(ogohlantirish)"]
    D -- "yo'q" --> F{"--strict?"}
    F -- "ha" --> X
    F -- "yo'q" --> G["fixture: src/data/snapshot.json<br/>(ogohlantirish)"]
```

Skript quyidagilarni oladi: `/api/v1/profile/`, `/experience/`, `/skills/`, `/projects/`, keyin har bir `/projects/{slug}/` (case study shu yerda). Javob **zod** sxemasi bilan tekshiriladi (`frontend/src/types.ts` bilan bir xil shakl): enum qiymatlar, sanalar (`YYYY-MM`), noyob `slug`/skill `id`, loyiha ko'nikmalari mavjudligi, diagramma chiziqlari mavjud tugunlarga ulanganligi.

- **API ishlamasa** (ulanib bo'lmadi, vaqt tugadi, 5xx, 404): zaxiraga o'tiladi. 5xx va 429 da 2 marta qayta uriniladi.
- **API javob berdi, lekin shakl noto'g'ri:** build **yiqiladi**, zaxiraga o'tilmaydi. Aks holda buzuq backend jimgina eski kontentni yashirib qo'yardi.
- Bitta loyiha yoki rasm ham olinmasa, butun snapshot yarim holda yozilmaydi: hammasi yoki zaxira.

## Rasmlar

API loyiha rasmlarining URL'ini beradi. Skript ularni yuklab `public/snapshot-media/` ga qo'yadi va snapshot'dagi URL'ni `/snapshot-media/<nom>` ga almashtiradi, shuning uchun API tushganda rasmlar sinmaydi. Xavfsizlik:

- fayl faqat **API manzilining o'zidan** olinadi (javobdagi boshqa host e'tiborga olinmaydi);
- nom `[A-Za-z0-9._-]+.(jpg|jpeg|png|webp)` bo'lishi shart (`../`, SVG va boshqa kengaytmalar rad etiladi);
- fayl **haqiqiy rasm** ekani bayt belgisi bilan tekshiriladi va kengaytmaga mos bo'lishi kerak; hajm ≤ 8 MB.

Profil `avatar` va `resume` (PDF) maydonlari API'da bor, lekin frontend hozircha ishlatmaydi, shuning uchun snapshot'ga tushmaydi.

## Buyruqlar (frontend/ papkasida)

| Buyruq | Nima qiladi |
|---|---|
| `npm run build` | oldidan skript o'zi ishlaydi (`prebuild`), keyin `tsc` va `vite build` |
| `npm run snapshot` | API'dan olib **`frontend/snapshot/`** ga ham saqlaydi (oxirgi yaxshi nusxa). API ishlamasa xato beradi. |
| `npm test` | skript testlari (Node'ning o'z test runner'i, 26 ta) |
| `node scripts/build-snapshot.mjs --strict` | fixture'ga tushmaydi |

`frontend/snapshot/` **commit qilinadi**. Uni haqiqiy (production) API ishlab turganda yangilang:

```powershell
cd frontend
$env:SNAPSHOT_API_URL = "https://api.example.com"
npm run snapshot
```

Keyin `frontend/snapshot/` ni commit qiling. Lokal dev bazadan olingan nusxani commit qilmang.

## Sozlamalar

API manzili: `--api=URL`, yoki `SNAPSHOT_API_URL`, yoki `VITE_API_BASE_URL` (jarayon env'i yoki `frontend/.env.local` / `.env`). Qolganlari `frontend/.env.example` da:

| O'zgaruvchi | Ma'nosi |
|---|---|
| `SNAPSHOT_STRICT=1` | `--strict` bilan bir xil. **Vercel production uchun tavsiya:** API ham, zaxira nusxa ham bo'lmasa deploy yiqiladi (fixture chiqib ketmaydi). |
| `SNAPSHOT_RETRIES`, `SNAPSHOT_TIMEOUT_MS` | qayta urinishlar (2), bitta so'rov vaqti (10 000 ms) |
| `VITE_USE_FIXTURE=1` | faqat dev: generated snapshot bo'lsa ham fixture'ni ko'rsatadi (qoralama case study'larni ko'rish uchun) |

## Fayllar

| Yo'l | Git'da | Vazifa |
|---|---|---|
| `src/data/snapshot.json` | ha | qo'lda yozilgan **fixture** (oxirgi zaxira, `source: "fixture"`). Backend testi shu fayl bilan API shaklini solishtiradi. |
| `src/data/generated/snapshot.json` | yo'q | skript yozadi; `src/data/index.ts` shuni birinchi o'qiydi |
| `public/snapshot-media/` | yo'q | yuklab olingan rasmlar |
| `snapshot/snapshot.json`, `snapshot/media/` | **ha** | oxirgi yaxshi nusxa (`npm run snapshot`) |

`source` qiymati: `api` (shu build'da API'dan), `cache` (API o'chiq edi, `snapshot/` ishlatildi), `fixture`. Dev rejimida pastki chap burchakdagi yorliq shuni ko'rsatadi. Footer va CV'dagi "Yangilangan" sanasi `generated_at` dan keladi (zaxira nusxada: o'sha nusxa olingan sana).

## Kontakt formasi (API o'chiq bo'lsa)

Forma 12 soniyada javob olmasa so'rovni to'xtatadi (`yuborilmoqda`da qotib qolmaydi) va "server bilan aloqa yo'q" deb, shu joyning o'zida **email** va (berilgan bo'lsa) **Telegram** havolasini ko'rsatadi. So'rov bilan `locale` (`uz`/`en`) ham yuboriladi.

## Hali qilinmagan

- Marshrutlarni snapshot'dan oldindan render qilish (SEO), 5-bosqichda.
- Vercel sozlamasi va CI'da `npm test` / `npm run build` (6-bosqich).
- Profil `avatar` va `resume` ni saytda ko'rsatish.
