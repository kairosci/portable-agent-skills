#!/usr/bin/env python3
"""Check every catalog entry against its pinned upstream submodule."""

import json
import re
import subprocess
from pathlib import Path

import yaml

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "skill-sources.json").read_text(encoding="utf-8"))
sources = manifest.get("sources", {})
skills = manifest.get("skills", [])
errors = []
if len(skills) != 200:
    errors.append(f"expected 200 skill mappings, found {len(skills)}")
if len({entry.get("name") for entry in skills}) != len(skills):
    errors.append("manifest contains duplicate skill names")

module_config = subprocess.run(
    ["git", "config", "--file", str(root / ".gitmodules"), "--get-regexp", r"^submodule\..*\.path$"],
    check=True,
    capture_output=True,
    text=True,
).stdout.splitlines()
module_paths = {line.split(None, 1)[1] for line in module_config}

for key, source in sources.items():
    relpath = source.get("path", "")
    module = root / relpath
    if relpath not in module_paths:
        errors.append(f"{key}: {relpath} is not registered in .gitmodules")
        continue
    if not module.is_dir():
        errors.append(f"{key}: submodule is not initialized at {relpath}")
        continue
    commit = subprocess.run(
        ["git", "-C", str(module), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if commit != source.get("commit"):
        errors.append(f"{key}: manifest pin {source.get('commit')} differs from checked out commit {commit}")

for skill in skills:
    name = skill.get("name", "")
    key = skill.get("source")
    source = sources.get(key)
    if source is None:
        errors.append(f"{name}: unknown source {key!r}")
        continue
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        errors.append(f"invalid skill name {name!r}")
        continue
    source_skill = (root / source["path"] / skill.get("path", "")).resolve()
    source_root = (root / source["path"]).resolve()
    if source_root not in source_skill.parents:
        errors.append(f"{name}: source path escapes its submodule")
        continue
    source_file = source_skill / "SKILL.md"
    catalog_file = root / "skills" / name / "SKILL.md"
    if not source_file.is_file() or not catalog_file.is_file():
        errors.append(f"{name}: source or normalized catalog SKILL.md is missing")
        continue
    source_text = source_file.read_text(encoding="utf-8")
    try:
        source_frontmatter = yaml.safe_load(source_text.split("---", 2)[1])
    except yaml.YAMLError as exc:
        errors.append(f"{name}: invalid upstream frontmatter: {exc}")
        continue
    if not isinstance(source_frontmatter, dict) or source_frontmatter.get("name") != name:
        errors.append(f"{name}: upstream frontmatter name differs from directory")

if errors:
    raise SystemExit("Source validation failed:\n" + "\n".join(errors))
print(f"Source validation passed: {len(skills)} skills map to {len(sources)} pinned submodules.")
