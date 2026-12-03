#!/usr/bin/env bash
set -euo pipefail

SCRIPT_PATH="$(readlink -f "${BASH_SOURCE[0]}")"
ROOT="$(cd "$(dirname "$SCRIPT_PATH")/.." && pwd)"
PROFILE_STATE="$HOME/.config/agent-skills/profile"

if [[ "${1:-}" == "--list" || "${1:-}" == "-h" || "${1:-}" == "--help" || "" == "${1:-}" ]]; then
  if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
    echo "Usage: skills-on <group> [group ...]"
    echo "Groups add to the current selection and persist across catalog updates."
    exit 0
  fi
  if [[ -f "$PROFILE_STATE" ]]; then
    echo "Active selection: $(<"$PROFILE_STATE")"
  else
    echo "Active selection: software-development"
  fi
  echo "Groups: developer (includes security), design, cloud, data-ai, research, docs, integrations, product, creative, all."
  exit 0
fi

declare -A seen=()
groups=()
add_group() {
  local group="$1"
  case "$group" in
    developer|dev|security) group="software-development" ;;
    cloud) group="cloud" ;;
    cloud-ai|data-ai|design|docs|integrations|product|research|creative|all|software-development) ;;
    *)
      echo "Unknown group '$group'. Run 'skills-on --list' to see available groups." >&2
      exit 2
      ;;
  esac
  python3 "$ROOT/scripts/validate_profiles.py" --select "$group" >/dev/null
  if [[ -z "${seen[$group]:-}" ]]; then
    groups+=("$group")
    seen[$group]=1
  fi
}

for argument in "$@"; do
  IFS=',' read -r -a items <<< "$argument"
  for item in "${items[@]}"; do
    item="${item//[[:space:]]/}"
    [[ -n "$item" ]] && add_group "$item"
  done
done

if [[ -f "$PROFILE_STATE" ]]; then
  current="$(<"$PROFILE_STATE")"
  IFS=',' read -r -a existing <<< "$current"
  for group in "${existing[@]}"; do
    [[ -n "$group" ]] && add_group "$group"
  done
else
  add_group software-development
fi

if [[ -n "${seen[all]:-}" ]]; then
  groups=(all)
fi

profile="$(IFS=,; echo "${groups[*]}")"
"$ROOT/scripts/install-skills.sh" --profile "$profile"
echo "Enabled: $profile"
