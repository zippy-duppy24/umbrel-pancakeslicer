#!/usr/bin/env bash
# Start the package the way umbrelOS does and check that it answers and can store data.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
work="$(mktemp -d)"
export NETWORK_IP=10.21.0.0 APP_DATA_DIR="$work/app"
cp -r "$root/pancake-slicer" "$APP_DATA_DIR"
rm "$APP_DATA_DIR/data/pancakeslicer/.gitkeep"
sudo chown -R 1000:1000 "$APP_DATA_DIR/data"

cat > "$work/umbrel.yml" <<'YAML'
services:
  app_proxy:
    image: scratch
    profiles: [never]
  server:
    ports: ["127.0.0.1:6869:6868"]
networks:
  default:
    ipam:
      config:
        - subnet: 10.21.0.0/16
YAML

compose() { docker compose -p pancake-smoke -f "$APP_DATA_DIR/docker-compose.yml" -f "$work/umbrel.yml" "$@"; }
cleanup() {
  compose logs --tail 50 server || true
  compose down || true
  sudo rm -rf "$work"
}
trap cleanup EXIT

compose up -d
for _ in $(seq 30); do
  # The host name matters: PancakeSlicer rejects names it does not trust.
  if curl -fsS --noproxy '*' -H 'Host: umbrel.local:6869' http://127.0.0.1:6869/api/healthz -o /dev/null \
    && curl -fsS --noproxy '*' -H 'Host: umbrel.local:6869' http://127.0.0.1:6869/ -o /dev/null; then
    sudo test -d "$APP_DATA_DIR/data/pancakeslicer/library"
    echo "Smoke test passed"
    exit 0
  fi
  sleep 2
done
echo "PancakeSlicer did not become ready" >&2
exit 1
