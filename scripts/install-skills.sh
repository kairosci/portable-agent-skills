#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CATALOG="$ROOT/skills"
BACKUP_ROOT="${SKILLS_BACKUP_ROOT:-$HOME/.local/state/kairosci-skills-backup/$(date +%Y%m%d-%H%M%S)}"

python3 "$ROOT/scripts/validate_portability.py" "$CATALOG" --expected-count 150

# Shared Agent Skills path plus native global discovery paths.
targets=(
  "$HOME/.agents/skills"
  "$HOME/.codex/skills"
  "$HOME/.claude/skills"
  "$HOME/.config/opencode/skills"
  "$HOME/.gemini/antigravity/skills"
  "$HOME/.vibe/skills"
)

for target in "${targets[@]}"; do
  mkdir -p "$target"
  while IFS= read -r -d '' skill_dir; do
    name="$(basename "$skill_dir")"
    link="$target/$name"
    if [[ -L "$link" && "$(readlink -f "$link" || true)" == "$(readlink -f "$skill_dir")" ]]; then
      continue
    fi
    if [[ -e "$link" || -L "$link" ]]; then
      if [[ -d "$link" && ! -L "$link" && -f "$link/SKILL.md" ]]; then
        backup="$BACKUP_ROOT${target#"$HOME"}/$name"
        mkdir -p "$(dirname "$backup")"
        mv "$link" "$backup"
      else
        echo "Refusing to replace unrelated path: $link" >&2
        exit 1
      fi
    fi
    ln -s "$skill_dir" "$link"
  done < <(find "$CATALOG" -mindepth 2 -maxdepth 2 -type f -name SKILL.md -print0 | sort -z | xargs -0 -n1 dirname -z)
done

echo "Installed 150 linked skills from $CATALOG."
if [[ -d "$BACKUP_ROOT" ]]; then
  echo "Previous skill folders backed up under $BACKUP_ROOT"
fi
