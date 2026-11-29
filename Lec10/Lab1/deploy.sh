#!/usr/bin/env bash
set -Eeuo pipefail

: "${IMAGE:?IMAGE must be set to the full GHCR image reference}"
CONTAINER_NAME="${CONTAINER_NAME:-flask-api}"
HOST_PORT="${HOST_PORT:-8000}"
APP_PORT="${APP_PORT:-8000}"
PREVIOUS_IMAGE=""

if docker inspect "$CONTAINER_NAME" >/dev/null 2>&1; then
  PREVIOUS_IMAGE="$(docker inspect --format '{{.Config.Image}}' "$CONTAINER_NAME")"
fi

rollback() {
  echo "Deployment failed; rolling back."
  docker rm -f "$CONTAINER_NAME" >/dev/null 2>&1 || true
  if [[ -n "$PREVIOUS_IMAGE" ]]; then
    docker run -d --name "$CONTAINER_NAME" --restart unless-stopped \
      -p "${HOST_PORT}:${APP_PORT}" "$PREVIOUS_IMAGE" >/dev/null
  fi
}
trap rollback ERR

docker pull "$IMAGE"
docker rm -f "$CONTAINER_NAME" >/dev/null 2>&1 || true
docker run -d --name "$CONTAINER_NAME" --restart unless-stopped \
  -p "${HOST_PORT}:${APP_PORT}" "$IMAGE" >/dev/null

for attempt in {1..20}; do
  if curl --fail --silent --show-error "http://127.0.0.1:${HOST_PORT}/healthz" >/dev/null; then
    trap - ERR
    echo "Deployment succeeded: ${IMAGE}"
    exit 0
  fi
  sleep 2
done

echo "Readiness check failed."
exit 1
