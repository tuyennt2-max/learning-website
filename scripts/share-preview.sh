#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
compose() { docker compose --env-file .env.public -f compose.public.yaml "$@"; }
compose up -d tunnel
for i in $(seq 1 30); do
  PUBLIC_HOST=$(compose logs tunnel | grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' | tail -1 | cut -d/ -f3)
  if [ -n "$PUBLIC_HOST" ]; then
    export PUBLIC_HOST
    compose up -d web
    echo "https://$PUBLIC_HOST"
    exit 0
  fi
  sleep 1
done
compose logs --tail 5 tunnel
exit 1
