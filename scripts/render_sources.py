#!/usr/bin/env python3
"""Render direct prose source documentation from skill-sources.json."""

import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "skill-sources.json").read_text(encoding="utf-8"))
lines = [
    "# Sources and update model",
    "",
    f"The catalog contains {len(manifest['skills'])} selected skills from {len(manifest['sources'])} pinned upstream repositories. Git submodules can pin repositories, not folders inside a repository, so each upstream repository is checked out once and each skill records its exact source folder in the manifest.",
    "",
    "Run `./scripts/update-skills.sh --latest` to advance every configured source to its upstream branch, regenerate the normalized catalog, validate the mappings, and refresh the installed agents. Run `./scripts/update-skills.sh --pinned` to restore the commits recorded in the manifest. The weekly GitHub workflow performs the same refresh and opens a pull request for review when upstreams change.",
    "",
]
for key, source in manifest["sources"].items():
    skills = [skill for skill in manifest["skills"] if skill["source"] == key]
    names = ", ".join(
        f"`{skill['name']}` from `{skill['path']}`" for skill in skills
    ) or "no selected skills yet"
    lines.append(
        f"{source.get('name', key)} is sourced from {source['url']} at commit `{source['commit']}` in submodule `{source['path']}`. It contributes {len(skills)} skills: {names}."
    )
    lines.append("")
(root / "SOURCES.md").write_text("\n".join(lines), encoding="utf-8")
