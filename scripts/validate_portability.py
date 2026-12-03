#!/usr/bin/env python3
"""Validate the portable Agent Skills catalog."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

import yaml

STANDARD_FIELDS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PORTABILITY_HEADING = "## Cross-agent execution"


def _read_frontmatter(path: Path) -> tuple[dict[str, Any] | None, str, str | None]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None, text, "missing YAML frontmatter"
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text, "unterminated YAML frontmatter"
    raw = text[4:end]
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError as exc:
        return None, text[end + 5 :], f"invalid YAML frontmatter: {exc}"
    if not isinstance(data, dict):
        return None, text[end + 5 :], "frontmatter must be a YAML mapping"
    return data, text[end + 5 :], None


def audit_skill(skill_dir: Path) -> list[str]:
    path = skill_dir / "SKILL.md"
    findings: list[str] = []
    if not path.is_file():
        return [f"{skill_dir}: missing SKILL.md"]

    frontmatter, body, error = _read_frontmatter(path)
    if error:
        return [f"{path}: {error}"]
    assert frontmatter is not None

    unknown = sorted(set(frontmatter) - STANDARD_FIELDS)
    if unknown:
        findings.append(f"{path}: nonstandard frontmatter field(s): {', '.join(unknown)}")

    name = frontmatter.get("name")
    if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name) or len(name) > 64:
        findings.append(f"{path}: name must be 1-64 lowercase letters, digits, or single hyphens")
    elif name != skill_dir.name:
        findings.append(f"{path}: name {name!r} does not match directory {skill_dir.name!r}")

    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip() or len(description) > 1024:
        findings.append(f"{path}: description must be nonempty and at most 1024 characters")

    metadata = frontmatter.get("metadata")
    if metadata is not None and (
        not isinstance(metadata, dict)
        or any(not isinstance(key, str) or not isinstance(value, str) for key, value in metadata.items())
    ):
        findings.append(f"{path}: metadata must be a mapping of string keys to string values")

    if PORTABILITY_HEADING not in body:
        findings.append(f"{path}: missing {PORTABILITY_HEADING} section")

    return findings


def audit_catalog(root: Path, expected_count: int = 200) -> list[str]:
    if not root.is_dir():
        return [f"{root}: catalog directory does not exist"]
    skill_dirs = sorted(path for path in root.iterdir() if path.is_dir() and (path / "SKILL.md").is_file())
    findings: list[str] = []
    if len(skill_dirs) != expected_count:
        findings.append(f"{root}: expected {expected_count} skills, found {len(skill_dirs)}")
    for skill_dir in skill_dirs:
        findings.extend(audit_skill(skill_dir))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=Path("skills"))
    parser.add_argument("--expected-count", type=int, default=200)
    args = parser.parse_args()
    findings = audit_catalog(args.root, expected_count=args.expected_count)
    if findings:
        print("\n".join(findings))
        print(f"\nPortability audit failed with {len(findings)} finding(s).")
        return 1
    print(f"Portability audit passed: {args.expected_count} skills, standard frontmatter, agent-adaptation section.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
