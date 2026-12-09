#!/usr/bin/env bash
# Готовит локальные секреты для docker compose
# Запускать один раз перед первым docker compose up
set -euo pipefail

# Переходим в корень проекта
cd "$(dirname "$0")/.."

# Каталог для секретов
mkdir -p secrets

# Пароль БД генерируем случайным, если файла ещё нет
if [ ! -f secrets/db_password.txt ]; then
    umask 077
    openssl rand -hex 16 > secrets/db_password.txt
    echo "Создан secrets/db_password.txt"
else
    echo "secrets/db_password.txt уже существует — оставляем как есть"
fi

# TLS-сертификат и ключ для nginx, если их ещё нет
if [ ! -f certs/cert.pem ] || [ ! -f certs/key.pem ]; then
    ./scripts/gen_cert.sh
else
    echo "certs/cert.pem и certs/key.pem уже существуют — оставляем как есть"
fi

echo "Готово. Теперь docker compose up -d --build"
