#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="${1:---latest}"
if [[ $# -gt 1 || ( "$MODE" != "--latest" && "$MODE" != "--pinned" ) ]]; then
  echo "Usage: $0 [--latest|--pinned]" >&2
  exit 2
fi

if [[ "$MODE" == "--latest" ]]; then
  git -C "$ROOT" submodule update --init --recursive --remote
else
  git -C "$ROOT" submodule update --init --recursive
fi
python3 "$ROOT/scripts/sync_skills.py" --root "$ROOT" --expected-count 200
python3 "$ROOT/scripts/validate_portability.py" "$ROOT/skills" --expected-count 200
"$ROOT/scripts/install-skills.sh"

echo "Submodule pins and all local skill links are up to date. Review and commit skill-sources.json and gitlink changes to record this update."
