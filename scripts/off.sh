#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")/.." && pwd)"
PROFILE_STATE="$HOME/.config/agent-skills/profile"

if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  echo "Usage: skills-off <group> [group ...]"
  echo "Groups remove from the current selection; select multiple groups in one call."
  exit 0
fi
if [[ "${1:-}" == "--list" || -z "${1:-}" ]]; then
  echo "Active selection: $(if [[ -f "$PROFILE_STATE" ]]; then cat "$PROFILE_STATE"; else echo software-development; fi)"
  echo "Groups: developer (includes security), design, cloud, data-ai, research, docs, integrations, product, creative, all."
  echo "Usage: skills-off design cloud"
  exit 0
fi

canonical_group() {
  case "$1" in
    developer|dev|security) printf software-development ;;
    software-development|cloud|cloud-ai|data-ai|design|docs|integrations|product|research|creative|all) printf '%s' "$1" ;;
    *) echo "Unknown group '$1'. Run 'skills-off --list' to see available groups." >&2; exit 2 ;;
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
  [[ "$group" == all ]] && { groups=(none); break; }
  filtered=()
  found=false
  for current_group in "${groups[@]}"; do
    if [[ "$current_group" == "$group" || "$current_group" == "!$group" ]]; then
      found=true
      continue
    fi
    filtered+=("$current_group")
  done
  groups=("${filtered[@]}")
  # Exclusions matter when a broad group (especially all) also contains these skills.
  groups+=("!$group")
done

# Remove redundant exclusions if no broad profile can reintroduce the group.
# Retaining them is harmless and makes the selection stable as groups are added later.
declare -A seen=()
unique=()
for group in "${groups[@]}"; do
  [[ -n "${seen[$group]:-}" ]] && continue
  seen[$group]=1
  unique+=("$group")
done
groups=("${unique[@]}")
((${#groups[@]})) || groups=(none)
profile="$(IFS=,; echo "${groups[*]}")"
"$ROOT/scripts/install-skills.sh" --profile "$profile"
echo "Disabled: ${requested[*]}"
echo "Active selection: $profile"
