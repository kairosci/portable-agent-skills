#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODE="${1:---latest}"
"$ROOT/scripts/refresh-catalog.sh" "$MODE"
"$ROOT/scripts/install-skills.sh"
echo "Upstream pins, the 200-skill catalog, and mise-detected agent links are current. Commit the reviewed catalog and submodule changes to record the update."
