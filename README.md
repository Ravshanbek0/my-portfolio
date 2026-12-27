# my-portfolio

Fullstack dasturchi portfolio sayti: **React + Vite + TypeScript + Tailwind** frontend va **Django + DRF + PostgreSQL** backend.

Sayt kontentni build vaqtida backend API'dan oladi (snapshot), shuning uchun backend uxlab yotgan bo'lsa ham ochiladi. Faqat kontakt formasi API'ga murojaat qiladi (xabar avval bazaga yoziladi, keyin Telegramga yuboriladi).

| Papka | Nima |
|---|---|
| `frontend/` | React 19, Vite, TypeScript, Tailwind v4; uz/en tillari |
| `backend/` | Django 5.2 LTS, DRF, drf-spectacular, 2FA'li admin, kontakt formasi, 194 test |
| `docs/` | dizayn qarorlari, backend, snapshot va deploy hujjatlari |
| `render.yaml` | Render Blueprint (backend + statik sayt; baza Neon'da) |

## Hujjatlar

- [Backend](docs/backend.md): API, xavfsizlik, testlar
- [Frontend dizayni](docs/frontend-design.md)
- [Snapshot arxitekturasi](docs/snapshot.md)
- [Deploy: Neon + Render](docs/deploy-render-neon.md)

## Lokal ishga tushirish

```powershell
cd backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py seed_portfolio
.venv\Scripts\python manage.py runserver 127.0.0.1:8001
```

```powershell
cd frontend
npm install
npm run dev
```
