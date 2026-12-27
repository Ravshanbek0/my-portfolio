import os

from django.core.wsgi import get_wsgi_application

from apps.common import keepalive

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")
application = get_wsgi_application()

# Render tekin servisi uxlab qolmasin: faqat RENDER_EXTERNAL_URL bor bo'lsa ishga tushadi
# (lokal, testlar va manage.py buyruqlarida bu fayl import qilinmaydi). Har gunicorn worker o'zi.
keepalive.start()
