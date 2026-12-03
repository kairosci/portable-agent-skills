#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CATALOG="$ROOT/skills"
PROFILE_STATE="$HOME/.config/agent-skills/profile"
BACKUP_ROOT="${SKILLS_BACKUP_ROOT:-$HOME/.local/state/agent-skills-backup/$(date +%Y%m%d-%H%M%S)}"

profile="${SKILLS_PROFILE:-}"
while (($#)); do
  case "$1" in
    --profile)
      [[ $# -ge 2 ]] || { echo "--profile requires a value" >&2; exit 2; }
      profile="$2"
      shift 2
      ;;
    --list-profiles)
      python3 "$ROOT/scripts/validate_profiles.py" --list
      exit 0
      ;;
    -h|--help)
      echo "Usage: $0 [--profile software-development[,design[,cloud,...]]|all] [--list-profiles]"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 2
      ;;
  esac
done

if [[ -z "$profile" && -f "$PROFILE_STATE" ]]; then
  profile="$(<"$PROFILE_STATE")"
fi
profile="${profile:-software-development}"
selected_output="$(python3 "$ROOT/scripts/validate_profiles.py" --select "$profile")"
selected_skills=()
if [[ -n "$selected_output" ]]; then
  mapfile -t selected_skills <<< "$selected_output"
fi

python3 "$ROOT/scripts/validate_portability.py" "$CATALOG" --expected-count 200

if command -v mise >/dev/null 2>&1; then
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
else
  detection=()
  echo "mise is unavailable; installing the selected group in the shared agent skill cache."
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
if ((${#targets[@]} == 0)); then
  targets+=("$HOME/.agents/skills")
  active_paths+=("$HOME/.agents/skills")
  echo "No supported mise runtime was detected; installing the profile in the shared Agent Skills directory."
fi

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

python3 - "$CATALOG" "$BACKUP_ROOT" "$profile" "${#targets[@]}" "${#stale_roots[@]}" "${targets[@]}" "${stale_roots[@]}" "${selected_skills[@]}" <<'PY_INSTALL'
from pathlib import Path
import shutil
import sys

catalog = Path(sys.argv[1]).resolve()
backup_root = Path(sys.argv[2])
profile = sys.argv[3]
target_count = int(sys.argv[4])
stale_count = int(sys.argv[5])
targets_start = 6
targets = [Path(value) for value in sys.argv[targets_start:targets_start + target_count]]
stale_start = targets_start + target_count
stale_roots = [Path(value) for value in sys.argv[stale_start:stale_start + stale_count]]
selected_names = set(sys.argv[stale_start + stale_count:])
all_skills = {path.parent.name: path.parent.resolve() for path in catalog.glob("*/SKILL.md")}
skills = {name: all_skills[name] for name in selected_names}
active_root = Path.home() / ".config" / "agent-skills" / "active"

for root in stale_roots:
    for link in root.iterdir():
        if link.is_symlink() and link.resolve(strict=False) == catalog / link.name:
            link.unlink()

for target in targets:
    target.mkdir(parents=True, exist_ok=True)
    for link in target.iterdir():
        if link.is_symlink() and link.resolve(strict=False).parent == catalog:
            if link.name not in skills:
                link.unlink()
    for name, skill in sorted(skills.items()):
        link = target / name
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

active_root.mkdir(parents=True, exist_ok=True)
for link in active_root.iterdir():
    if link.is_symlink() and link.resolve(strict=False).parent == catalog and link.name not in skills:
        link.unlink()
for name, skill in sorted(skills.items()):
    link = active_root / name
    if link.is_symlink() and link.resolve(strict=False) == skill:
        continue
    if link.exists() or link.is_symlink():
        raise SystemExit(f"Refusing to replace unrelated active skill path: {link}")
    link.symlink_to(skill, target_is_directory=True)

print(f"Activated profile '{profile}' ({len(skills)} skills) in the shared agent cache and {len(targets)} mise-detected agent directories.")
if backup_root.exists():
    print(f"Previous skill folders backed up under {backup_root}")
PY_INSTALL

mkdir -p "$(dirname "$PROFILE_STATE")"
printf '%s\n' "$profile" > "$PROFILE_STATE"
"$ROOT/scripts/install-on-plugin.sh"
