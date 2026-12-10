FROM composer:2 AS composer

FROM php:8.4-cli
RUN apt-get update \
    && apt-get install -y --no-install-recommends libsqlite3-dev unzip \
    && (php -m | grep -qx pdo_sqlite || docker-php-ext-install pdo_sqlite) \
    && rm -rf /var/lib/apt/lists/*

COPY --from=composer /usr/bin/composer /usr/local/bin/composer
ENV COMPOSER_ALLOW_SUPERUSER=1
WORKDIR /app

COPY laravel/ ./
COPY dades-demo.json /demo/dades-demo.json
RUN mkdir -p bootstrap/cache storage/framework/cache/data storage/framework/sessions \
    storage/framework/views storage/logs /data \
    && composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader

CMD ["sh", "arranca.sh"]
