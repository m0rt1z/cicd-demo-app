#!/usr/bin/env bash
# Roll the local student-app container back to the previous image tag.
# Usage: ansible/rollback.sh [APP_PORT]
# Tags are student-app:<BUILD_NUMBER>-<SHORT_SHA>; "previous" means the next
# lower build number among the locally available tags.
set -euo pipefail

APP_PORT="${1:-18080}"
REPO="student-app"

mapfile -t builds < <(
  docker images --format '{{.Repository}}:{{.Tag}}' \
    | grep -E "^${REPO}:[0-9]+-" \
    | sed -E "s|^${REPO}:([0-9]+)-.*|\1|" \
    | sort -n
)

if [ "${#builds[@]}" -lt 2 ]; then
  echo "Need at least two ${REPO}:<BUILD>-<SHA> tags locally to roll back" >&2
  exit 1
fi

current="$(docker inspect --format '{{.Config.Image}}' "${REPO}" 2>/dev/null || true)"
previous_index=$(( ${#builds[@]} - 2 ))
previous_build="${builds[$previous_index]}"
previous_tag="${REPO}:${previous_build}-$(
  docker images --format '{{.Repository}}:{{.Tag}}' \
    | sed -nE "s|^${REPO}:${previous_build}-(.*)|\1|p" | head -1
)"

echo "Current image: ${current:-<not running>}"
echo "Rolling back to: ${previous_tag} on 127.0.0.1:${APP_PORT}"
ansible-playbook "$(dirname "$0")/deploy.yml" \
  -e "image=${previous_tag}" \
  -e "app_port=${APP_PORT}"
