#!/bin/sh
set -e

cd /app/backend
python manage.py migrate --noinput
python manage.py collectstatic --noinput

exec gunicorn -k uvicorn.workers.UvicornWorker config.asgi:application \
    --bind 0.0.0.0:8000 \
    --workers 3 \
    --log-level info
