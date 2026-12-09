#!/usr/bin/env bash
# Генерирует самоподписанный сертификат для локальной разработки.
# Использование: ./scripts/gen_cert.sh [каталог]   (по умолчанию: certs)
set -euo pipefail

out_dir="${1:-certs}"
mkdir -p "$out_dir"

openssl req -x509 -newkey rsa:2048 -sha256 -nodes -days 365 \
    -keyout "$out_dir/key.pem" \
    -out "$out_dir/cert.pem" \
    -subj "/CN=localhost" \
    -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"

chmod 600 "$out_dir/key.pem"

echo "Готово: $out_dir/cert.pem и $out_dir/key.pem"
echo "Сертификат самоподписанный"
