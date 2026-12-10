#!/bin/sh
set -eu

touch "$DB_DATABASE"
# Clau efímera de la demo local.
APP_KEY="$(php artisan key:generate --show --no-interaction)"
export APP_KEY
php artisan migrate --force --no-interaction
php artisan db:seed --force --no-interaction
exec php artisan serve --host=0.0.0.0 --port=8000 --no-reload
