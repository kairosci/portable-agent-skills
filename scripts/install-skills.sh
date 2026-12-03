#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CATALOG="$ROOT/skills"
BACKUP_ROOT="${SKILLS_BACKUP_ROOT:-$HOME/.local/state/kairosci-skills-backup/$(date +%Y%m%d-%H%M%S)}"

python3 "$ROOT/scripts/validate_portability.py" "$CATALOG" --expected-count 200

if ! command -v mise >/dev/null 2>&1; then
  echo "mise is required to discover installed agent runtimes." >&2
  exit 1
fi

mapfile -t detection < <(mise ls --installed --json | python3 -c '
import json, sys
packages = json.load(sys.stdin)
mapping = {
    "codex": ("Codex", ".codex/skills"),
    "opencode": ("OpenCode", ".config/opencode/skills"),
    "antigravity-cli": ("Antigravity CLI and App", ".gemini/config/skills"),
    "pipx:mistral-vibe": ("Mistral Vibe", ".vibe/skills"),
    "claude-code": ("Claude Code", ".claude/skills"),
    "claude": ("Claude Code", ".claude/skills"),
    "gemini-cli": ("Gemini CLI", ".gemini/skills"),
    "cursor-agent": ("Cursor", ".cursor/skills"),
}
seen = set()
for package in sorted(packages):
    if package in mapping:
        name, path = mapping[package]
        if path not in seen:
            print(f"{name}\t{path}")
            seen.add(path)
')

if ((${#detection[@]} == 0)); then
  echo "mise found no supported installed agent runtimes." >&2
  exit 1
fi

targets=()
active_paths=()
for item in "${detection[@]}"; do
  name="${item%%$'\t'*}"
  relative_path="${item#*$'\t'}"
  targets+=("$HOME/$relative_path")
  active_paths+=("$HOME/$relative_path")
  echo "Detected $name with mise; installing to $HOME/$relative_path"
done

# Remove previously generated links from discovery roots that would make a
# shared Agent Skills client load the same entry more than once.
stale_targets=(
  "$HOME/.agents/skills"
  "$HOME/.claude/skills"
  "$HOME/.gemini/antigravity/skills"
)
stale_roots=()
for target in "${stale_targets[@]}"; do
  active=false
  for current in "${active_paths[@]}"; do
    [[ "$target" == "$current" ]] && active=true
  done
  if [[ "$active" == false && -d "$target" ]]; then
    stale_roots+=("$target")
  fi
done

python3 - "$CATALOG" "$BACKUP_ROOT" "${#targets[@]}" "${targets[@]}" "${stale_roots[@]}" <<'PY_INSTALL'
from pathlib import Path
import shutil
import sys

catalog = Path(sys.argv[1]).resolve()
backup_root = Path(sys.argv[2])
target_count = int(sys.argv[3])
targets = [Path(value) for value in sys.argv[4:4 + target_count]]
stale_roots = [Path(value) for value in sys.argv[4 + target_count:]]
skills = sorted(path.parent for path in catalog.glob("*/SKILL.md"))

for root in stale_roots:
    for link in root.iterdir():
        if link.is_symlink() and link.resolve(strict=False) == catalog / link.name:
            link.unlink()

for target in targets:
    target.mkdir(parents=True, exist_ok=True)
    for skill in skills:
        link = target / skill.name
        if link.is_symlink() and link.resolve(strict=False) == skill.resolve():
            continue
        if link.exists() or link.is_symlink():
            if link.is_dir() and not link.is_symlink() and (link / "SKILL.md").is_file():
                backup = backup_root / str(target).removeprefix(str(Path.home()) + "/") / skill.name
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(link), str(backup))
            else:
                raise SystemExit(f"Refusing to replace unrelated path: {link}")
        link.symlink_to(skill, target_is_directory=True)

print(f"Installed {len(skills)} skills into {len(targets)} mise-detected agent skill directories.")
if backup_root.exists():
    print(f"Previous skill folders backed up under {backup_root}")
PY_INSTALL
