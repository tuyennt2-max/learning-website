#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
compose() { docker compose -f compose.yaml -f compose.ngrok.yaml "$@"; }
if ! grep -Eq '^NGROK_AUTHTOKEN=[^[:space:]]+' .env.ngrok; then
  echo 'Thiếu NGROK_AUTHTOKEN trong .env.ngrok' >&2
  exit 1
fi
compose exec -T db pg_isready -h localhost
compose up -d --no-deps ngrok
for i in $(seq 1 30); do
  NGROK_HOST=$(compose logs --no-log-prefix ngrok | sed -nE 's/.*"url": *"https:\/\/([a-zA-Z0-9.-]+\.ngrok-free\.(app|dev))".*/\1/p' | tail -1)
  if [ -n "$NGROK_HOST" ]; then
    export NGROK_HOST
    compose up -d --no-deps --build public-web
    curl -fsS --retry 8 --retry-all-errors --retry-delay 2 -H 'ngrok-skip-browser-warning: 1' "https://$NGROK_HOST/login/" | grep -q csrfmiddlewaretoken
    echo "https://$NGROK_HOST"
    exit 0
  fi
  sleep 1
done
echo 'Không nhận được tên miền ngrok. Kiểm tra token và nhật ký ngrok.' >&2
exit 1
