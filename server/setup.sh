#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
docker compose version >/dev/null
if [ ! -e .env ]; then
    printf 'Enter the DNS hostname of this server (without https://)\n'
    read -r domain
    case "$domain" in
        *[!a-zA-Z0-9.-]*|'') echo 'Invalid hostname';exit 1;;
    esac
    token=$(openssl rand -hex 24)
    printf 'SYNC_HOST=%s\nAEGIS_INVITE=%s\n' "$domain" "$token" > .env
fi
docker compose config --quiet
docker compose up -d
echo "Keep .env private. It contains the invitation code."
