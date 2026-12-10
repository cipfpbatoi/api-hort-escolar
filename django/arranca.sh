#!/bin/sh
set -eu

python manage.py migrate --noinput
python manage.py prepara_demo
exec python manage.py runserver 0.0.0.0:8000 --noreload --insecure
