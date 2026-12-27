# Ko'p bosqichli image: kutubxonalar alohida bosqichda quriladi, yakuniy image kichik va root'siz ishlaydi.
FROM python:3.12-slim AS builder
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /build
COPY requirements.txt .
RUN python -m venv /opt/venv && /opt/venv/bin/pip install -r requirements.txt

FROM python:3.12-slim
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=config.settings.prod \
    MEDIA_ROOT=/data/media

RUN groupadd --system app && useradd --system --gid app --home-dir /app app \
    && mkdir -p /app /data/media && chown -R app:app /app /data

COPY --from=builder /opt/venv /opt/venv
WORKDIR /app
COPY --chown=app:app . .

# collectstatic faqat fayllarni yig'adi (baza kerak emas), shuning uchun vaqtinchalik qiymatlar yetadi.
RUN SECRET_KEY="build-only-$(head -c 48 /dev/urandom | base64 | tr -d '\n=+/')" \
    ADMIN_URL=build-only ALLOWED_HOSTS=localhost DATABASE_URL=sqlite:///:memory: \
    python manage.py collectstatic --noinput

USER app
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health/', timeout=3)"

# `sh` orqali: Windows'dan Git'ga tushgan fayl bajariladigan huquqsiz bo'lishi mumkin (Render buni Git'dan quradi).
ENTRYPOINT ["sh", "./entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "30", "--access-logfile", "-"]
