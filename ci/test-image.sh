#!/usr/bin/env bash
set -euo pipefail
image="${1:?image reference required}"
fixture="$(mktemp -d)"
container=""
cleanup() {
  if [[ -n "$container" ]]; then docker rm -f "$container" >/dev/null; fi
  rm -rf "$fixture"
}
trap cleanup EXIT
chmod 0755 "$fixture"
printf 'USER_MYSQL=ci-unused\nPWSD_MYSQL=ci-unused\n' > "$fixture/socket.env"
chmod 0644 "$fixture/socket.env"
docker run --rm "$image" php -l src/Chat.php
docker run --rm "$image" php -l bin/chat-server.php
docker run --rm "$image" php -r 'exit(extension_loaded("pdo_mysql") && extension_loaded("iconv") ? 0 : 1);'
container="$(docker run -d --memory 128m --cpus 1 --read-only --cap-drop ALL \
  --security-opt no-new-privileges -e PWSD_MYSQL=ci-unused \
  -v "$fixture/socket.env:/app/src/.env:ro" -p 127.0.0.1::8090 "$image")"
port="$(docker port "$container" 8090/tcp | cut -d: -f2)"
python3 ci/smoke-socket.py "$port"
