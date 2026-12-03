#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLUGIN="$ROOT/plugin/on"
AGENT_SKILLS="$HOME/.agents/skills"
AGENT_RULES="$HOME/.agents/AGENTS.md"
LOCAL_BIN="$HOME/.local/bin"

mkdir -p "$AGENT_SKILLS" "$LOCAL_BIN"

for link in "$AGENT_SKILLS/on" "$LOCAL_BIN/skills-on"; do
  target="$PLUGIN"
  [[ "$link" == "$LOCAL_BIN/skills-on" ]] && target="$ROOT/scripts/on.sh"
  if [[ -L "$link" && "$(readlink -f "$link")" == "$(readlink -f "$target")" ]]; then
    continue
  fi
  if [[ -e "$link" || -L "$link" ]]; then
    echo "Preserved existing path; install the profile switcher manually if needed: $link" >&2
    continue
  fi
  ln -s "$target" "$link"
done

python3 - "$AGENT_RULES" <<'PY_INSTALL'
from pathlib import Path
import sys

path = Path(sys.argv[1])
start = "<!-- agent-skill-profiles:start -->"
end = "<!-- agent-skill-profiles:end -->"
block = """<!-- agent-skill-profiles:start -->
## Skill profiles

When a user message starts with `/on` or asks to enable skill groups, run `~/.local/bin/skills-on` with the requested groups. The command adds groups to the active selection, updates the shared active skill cache, and refreshes native skill folders found through mise. For clients without native Agent Skills support, read only the matching `SKILL.md` from `~/.config/agent-skills/active/` when the task needs it. Use `skills-on --list` to show groups. This command changes skill groups, not the model or agent. If the command is unavailable, tell the user to run `./scripts/install-skills.sh` from the skills checkout.
<!-- agent-skill-profiles:end -->"""

path.parent.mkdir(parents=True, exist_ok=True)
content = path.read_text(encoding="utf-8") if path.exists() else ""
if (start in content) != (end in content):
    raise SystemExit(f"incomplete managed block in {path}")
if start in content:
    before, remainder = content.split(start, 1)
    _, after = remainder.split(end, 1)
    content = before.rstrip() + "\n\n" + block + after
else:
    content = content.rstrip() + "\n\n" + block + "\n"
temporary = path.with_suffix(path.suffix + ".tmp")
temporary.write_text(content, encoding="utf-8")
temporary.replace(path)
PY_INSTALL

echo "Installed the shared /on skill and skills-on shell command."
