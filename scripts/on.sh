#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
PROFILE_STATE="$HOME/.config/agent-skills/profile"

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  echo "Usage: skills-on <group> [group ...]"
  echo "Groups add to the current selection; select multiple groups in one call."
  exit 0
fi
if [[ "${1:-}" == "--list" || -z "${1:-}" ]]; then
  echo "Active selection: $(if [[ -f "$PROFILE_STATE" ]]; then cat "$PROFILE_STATE"; else echo software-development; fi)"
  echo "Groups: developer (includes security), design, cloud, data-ai, research, docs, integrations, product, creative, all."
  exit 0
fi

canonical_group() {
  case "$1" in
    developer|dev|security) printf software-development ;;
    software-development|cloud|cloud-ai|data-ai|design|docs|integrations|product|research|creative|all) printf '%s' "$1" ;;
    *) echo "Unknown group '$1'. Run 'skills-on --list' to see available groups." >&2; exit 2 ;;
  esac
}
requested=()
for argument in "$@"; do
  IFS=',' read -r -a items <<< "$argument"
  for item in "${items[@]}"; do
    item="${item//[[:space:]]/}"
    [[ -n "$item" ]] && requested+=("$(canonical_group "$item")")
  done
done

groups=()
if [[ -f "$PROFILE_STATE" ]]; then
  IFS=',' read -r -a current <<< "$(<"$PROFILE_STATE")"
  for group in "${current[@]}"; do
    [[ -n "$group" && "$group" != none ]] && groups+=("$group")
  done
else
  groups=(software-development)
fi

for group in "${requested[@]}"; do
  filtered=()
  for current_group in "${groups[@]}"; do
    [[ "$current_group" == "!$group" ]] || filtered+=("$current_group")
  done
  groups=("${filtered[@]}")
  found=false
  for current_group in "${groups[@]}"; do [[ "$current_group" == "$group" ]] && found=true; done
  [[ "$found" == true ]] || groups+=("$group")
done

# Selecting all is an explicit reset to the complete catalog.
for group in "${requested[@]}"; do
  if [[ "$group" == all ]]; then groups=(all); break; fi
done
((${#groups[@]})) || groups=(none)
profile="$(IFS=,; echo "${groups[*]}")"
"$ROOT/scripts/install-skills.sh" --profile "$profile"
echo "Enabled: $profile"
