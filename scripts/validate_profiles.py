#!/usr/bin/env python3
"""Validate skill installation profiles and print selected skill IDs."""

import argparse
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "skills"
PROFILES = ROOT / "skill-profiles.json"


def load_profiles():
    catalog_names = {path.parent.name for path in CATALOG.glob("*/SKILL.md")}
    data = json.loads(PROFILES.read_text())
    if not isinstance(data, dict) or not data:
        raise ValueError("profile configuration must be a non-empty JSON object")
    for profile, names in data.items():
        if not isinstance(profile, str) or not profile or not isinstance(names, list):
            raise ValueError(f"invalid profile definition: {profile!r}")
        if not names and profile != "none":
            raise ValueError(f"only the 'none' profile may be empty: {profile!r}")
        if len(names) != len(set(names)):
            raise ValueError(f"profile {profile!r} contains duplicate skill IDs")
        if "*" in names and names != ["*"]:
            raise ValueError(f"wildcard must be the only entry in profile {profile!r}")
        unknown = set(names) - catalog_names - {"*"}
        if unknown:
            raise ValueError(f"profile {profile!r} references unknown skills: {', '.join(sorted(unknown))}")
    if "software-development" not in data or "all" not in data or data["all"] != ["*"]:
        raise ValueError("profiles must include 'software-development' and an 'all' profile set to ['*']")
    if not set(data.get("security", [])) <= set(data["software-development"]):
        raise ValueError("the default software-development profile must include every security skill")
    if data.get("developer") != data["software-development"]:
        raise ValueError("the developer group must match software-development, including security")
    if not set(data.get("design", [])) <= set(data.get("creative", [])):
        raise ValueError("the design group must be contained in creative")
    return data, catalog_names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--list", action="store_true", help="list profiles and skill counts")
    action.add_argument("--select", help="comma-separated profile names")
    args = parser.parse_args()
    try:
        profiles, catalog_names = load_profiles()
        if args.list:
            for name, entries in profiles.items():
                count = len(catalog_names) if entries == ["*"] else len(entries)
                print(f"{name}\t{count}")
            return 0
        requested = [name.strip() for name in args.select.split(",") if name.strip()]
        if not requested or len(requested) != len(set(requested)):
            raise ValueError("provide one or more distinct profile names, optionally prefixed with '!'")
        positive = [name for name in requested if not name.startswith("!")]
        excluded = [name[1:] for name in requested if name.startswith("!")]
        if any(not name for name in excluded) or ("none" in positive and positive != ["none"]):
            raise ValueError("'none' must be the only positive profile and exclusions need a profile name")
        unknown_profiles = (set(positive) | set(excluded)) - profiles.keys()
        if unknown_profiles:
            raise ValueError(f"unknown profiles: {', '.join(sorted(unknown_profiles))}")
        selected = set()
        for name in positive:
            entries = profiles[name]
            selected.update(catalog_names if entries == ["*"] else entries)
        for name in excluded:
            entries = profiles[name]
            selected.difference_update(catalog_names if entries == ["*"] else entries)
        for name in sorted(selected):
            print(name)
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Profile validation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
