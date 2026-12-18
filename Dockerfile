# linux/amd64, matching Watson. PHP version observed on production: 8.5.4.
FROM composer:2.9.2@sha256:ebf71d99335126039325670627d3168fba3a1678e97740e9fbda69525f2831bf AS composer
FROM php:8.5.4-cli-bookworm@sha256:77dd422b6474af4310a79f6cf528b0daf1553bd96897698ea20ee9b6ea2b1091 AS runtime-base
RUN docker-php-ext-install pdo_mysql
FROM runtime-base AS dependencies
RUN apt-get update && apt-get install -y --no-install-recommends unzip
COPY --from=composer /usr/bin/composer /usr/local/bin/composer
WORKDIR /app
COPY composer.json composer.lock ./
COPY src/Chat.php src/Chat.php
COPY bin/chat-server.php bin/chat-server.php
RUN composer install --no-dev --no-interaction --prefer-dist --no-progress --no-scripts --no-plugins --optimize-autoloader \
 && composer check-platform-reqs --no-dev
FROM runtime-base
WORKDIR /app
COPY --from=dependencies /app /app
USER 33:33
EXPOSE 8090
CMD ["php", "bin/chat-server.php"]
