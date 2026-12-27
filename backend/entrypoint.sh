#!/bin/sh
# Har ishga tushishda: migratsiyalar va throttle kesh jadvali (ikkalasi ham takror ishga tushirilsa zarar qilmaydi).
set -e
python manage.py migrate --noinput
python manage.py createcachetable
exec "$@"
