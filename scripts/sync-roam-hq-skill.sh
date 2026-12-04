#!/usr/bin/env bash
# Replaces skills/roam-hq/ with the roam-hq skill and OpenAPI specs that
# developer.ro.am publishes. Roam's docs build (developer-docs/gen.sh in the
# main repository) is their source, so a docs deploy is what updates them.
#
#   scripts/sync-roam-hq-skill.sh
#
# Every file is downloaded and checked before anything is replaced, so a
# failed or partial download leaves the current skill as it is.

set -euo pipefail

cd "$(dirname "$0")/.."

base=${ROAM_DOCS_URL:-https://developer.ro.am}/roam-hq
skill_dir=skills/roam-hq
# The specs the skill links to, as gen.sh publishes them.
specs=(chat-v1 webhooks-v1 onair scim openapi chat webhooks)

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/references"

curl -fsSL --retry 3 "$base/SKILL.md" -o "$tmp/SKILL.md"
if [[ $(head -n 1 "$tmp/SKILL.md") != "---" ]] || ! grep -qx 'name: roam-hq' "$tmp/SKILL.md"; then
  echo "error: $base/SKILL.md is not the roam-hq skill" >&2
  exit 1
fi

for spec in "${specs[@]}"; do
  curl -fsSL --retry 3 "$base/references/$spec.json" -o "$tmp/references/$spec.json"
  if ! jq -e 'type == "object"' "$tmp/references/$spec.json" >/dev/null; then
    echo "error: $base/references/$spec.json is not a JSON object" >&2
    exit 1
  fi
done

rm -rf "$skill_dir"
mkdir -p "$skill_dir"
cp -R "$tmp/." "$skill_dir/"
echo "Synced $skill_dir from $base"
