#!/bin/sh
set -e

rm -rf /app/staticfiles
mkdir -p /app/staticfiles

python manage.py collectstatic --noinput
python manage.py migrate --noinput

exec "$@"
