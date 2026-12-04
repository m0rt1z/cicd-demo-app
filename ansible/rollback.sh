#!/usr/bin/env bash
# Roll the local student-app container back to the previous image tag.
# Usage: ansible/rollback.sh [APP_PORT]
# Tags are student-app:<BUILD_NUMBER>-<SHORT_SHA>. "Previous" is the highest
# build number strictly lower than the one the container currently runs.
set -euo pipefail

APP_PORT="${1:-18080}"
REPO="student-app"

current="$(docker inspect --format '{{.Config.Image}}' "${REPO}" 2>/dev/null || true)"
current_build="$(printf '%s' "$current" | sed -nE "s|^${REPO}:([0-9]+)-.*|\1|p")"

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

if [ -n "$current_build" ]; then
  previous_build="$(printf '%s\n' "${builds[@]}" | awk -v c="$current_build" '$1 < c' | sort -n | tail -1)"
else
  previous_build="$(printf '%s\n' "${builds[@]}" | sort -n | tail -2 | head -1)"
fi

if [ -z "$previous_build" ]; then
  echo "No older tag than ${current:-unknown} is available locally" >&2
  exit 1
fi

previous_short="$(docker images --format '{{.Repository}}:{{.Tag}}' \
  | sed -nE "s|^${REPO}:${previous_build}-(.*)|\1|p" | head -1)"
previous_tag="${REPO}:${previous_build}-${previous_short}"

echo "Current image:  ${current:-<not running>}"
echo "Rolling back to: ${previous_tag} on 127.0.0.1:${APP_PORT}"
ansible-playbook "$(dirname "$0")/deploy.yml" \
  -e "image=${previous_tag}" \
  -e "app_port=${APP_PORT}"
