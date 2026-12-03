#!/usr/bin/env python3
"""Build the portable catalog from its pinned upstream repositories."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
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
PORTABILITY_BLOCK = """## Cross-agent execution

- Use only capabilities exposed by the active runtime. Check its available tool descriptions, command help, configured connectors, permissions, and user-provided files before using a named capability.
- Map each requested action to an available equivalent while preserving the skill's intent, scope, and authorization boundaries. Treat host-specific tool names, slash commands, environment variables, and approval syntax in examples as labels for capabilities, not as universal APIs.
- Resolve bundled references and scripts relative to this skill directory. Use `SKILL_ROOT` only as a placeholder for the resolved directory containing this file; check prerequisites, then use an interpreter or command available in the active environment.
- If a required connector, permission, or runtime feature is missing, use a supported fallback or ask for the needed input. State the limitation and never claim an action or verification that did not occur.
- Do not assume a particular model provider, invocation syntax, subagent API, or permission model.
"""
TOOL_CAPABILITIES = {
    "read": "file reading",
    "read_file": "file reading",
    "write": "file writing",
    "write_file": "file writing",
    "edit": "file editing",
    "bash": "shell command execution",
    "shell": "shell command execution",
    "grep": "project text search",
    "glob": "file discovery",
    "websearch": "web search",
    "webfetch": "web page retrieval",
    "task": "agent delegation",
}
DESCRIPTION_OVERRIDES = {
    "claude-api": (
        "Use when building, reviewing, migrating, or documenting software that calls the Anthropic Claude API or SDK, "
        "or when evaluating Anthropic models, pricing, token limits, streaming, tool use, caching, or API migration."
    ),
    "hatch-pet": (
        "Use when designing, generating, repairing, validating, or packaging an animated character or pet sprite sheet. "
        "Target-service account actions apply only when the active runtime exposes the required integration."
    ),
    "verification-loop": (
        "Use when verifying code changes before reporting completion, especially when the project defines build, test, lint, or runtime acceptance checks."
    ),
    "eval-harness": (
        "Use when a prompt or agent workflow needs repeatable behavioral evaluations before it is trusted or changed."
    ),
    "skill-host-compat": (
        "Use when checking that an Agent Skill follows the open format and adapts its workflow to different agent runtimes."
    ),
    "internal-comms": (
        "Use when drafting or editing internal company communications that need to follow established formats and voice."
    ),
    "web-artifacts-builder": (
        "Use when creating interactive, multi-component HTML artifacts with modern web technologies."
    ),
}
COMPATIBILITY_OVERRIDES = {
    "hatch-pet": (
        "Sprite generation requires an image-generation capability or user-provided artwork; "
        "account-level pet creation or activation requires an integration for the target service."
    ),
}
BODY_OVERRIDES = {
    "skill-host-compat": """# Agent Skill Compatibility

## Purpose

Check whether a skill can be discovered and followed by clients that implement the Agent Skills format, including Codex, OpenCode, Antigravity, Claude Code, and Mistral Vibe.

## Validation

From the repository root, run:

```bash
python3 scripts/validate_portability.py skills --expected-count 150
```

Review every finding. Keep `SKILL.md` frontmatter within the Agent Skills fields, use a `name` that matches its directory, and make any external tool or service dependency explicit. Provider-specific files may be retained as optional adapters when the portable skill body does not depend on them.

## Runtime review

For each workflow, identify the requested capability separately from the example tool used to provide it. Check the active runtime's tools, permissions, configured connectors, local commands, and file access. State a fallback or exact limitation when a capability is unavailable. Do not promise that a skill can create an integration, credential, desktop action, or permission the runtime does not expose.
""",
}
AGENT_WORDING_SKILLS = {
    "algorithmic-art",
    "canvas-design",
    "doc-coauthoring",
    "eval-harness",
    "internal-comms",
    "verification-loop",
    "web-artifacts-builder",
}


def _frontmatter_parts(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        raise ValueError("source SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("source SKILL.md has unterminated YAML frontmatter")
    values = yaml.safe_load(text[4:end])
    if not isinstance(values, dict):
        raise ValueError("source SKILL.md frontmatter must be a YAML mapping")
    return values, text[end + 5 :]


def _tool_requirement(value: Any) -> str | None:
    if value is None:
        return None
    entries = value if isinstance(value, list) else re.split(r"[,\s]+", str(value))
    requirements = []
    for item in entries:
        name = str(item).strip()
        if not name:
            continue
        requirements.append(TOOL_CAPABILITIES.get(name.casefold(), f"host capability equivalent to {name}"))
    if not requirements:
        return None
    return "Requires host capabilities equivalent to: " + ", ".join(dict.fromkeys(requirements)) + "."


def normalize_skill(text: str, skill_name: str) -> str:
    frontmatter, body = _frontmatter_parts(text)
    if frontmatter.get("name") != skill_name:
        raise ValueError(
            f"source skill name {frontmatter.get('name')!r} does not match directory {skill_name!r}"
        )
    original_tool_allowlist = frontmatter.pop("allowed-tools", None)
    explicit_only = bool(frontmatter.pop("disable-model-invocation", False))

    unknown = sorted(set(frontmatter) - STANDARD_FIELDS)
    if unknown:
        raise ValueError(f"unsupported host-specific frontmatter fields: {', '.join(unknown)}")

    frontmatter["name"] = skill_name
    if skill_name in DESCRIPTION_OVERRIDES:
        frontmatter["description"] = DESCRIPTION_OVERRIDES[skill_name]
    if skill_name in COMPATIBILITY_OVERRIDES:
        frontmatter["compatibility"] = COMPATIBILITY_OVERRIDES[skill_name]
    requirement = _tool_requirement(original_tool_allowlist)
    if requirement:
        current = str(frontmatter.get("compatibility", "")).strip()
        frontmatter["compatibility"] = "; ".join(part for part in (current, requirement) if part)
    if "compatibility" in frontmatter and (
        not isinstance(frontmatter["compatibility"], str) or len(frontmatter["compatibility"]) > 500
    ):
        raise ValueError(f"compatibility for {skill_name} must be a string no longer than 500 characters")

    metadata = frontmatter.get("metadata")
    if isinstance(metadata, dict):
        frontmatter["metadata"] = {str(key): str(value) for key, value in metadata.items()}

    if skill_name in BODY_OVERRIDES:
        body = BODY_OVERRIDES[skill_name]

    body = _normalize_body(body, skill_name)

    if "Cross-agent execution" not in body:
        section = PORTABILITY_BLOCK
        if explicit_only:
            section += "\n**Invocation:** Run this workflow only when the user explicitly requests it.\n"
        match = re.search(r"\A(\s*#[^\n]+\n(?:\s*\n)?)", body)
        if match:
            body = body[: match.end()] + "\n" + section + "\n" + body[match.end() :].lstrip("\n")
        else:
            body = section + "\n" + body.lstrip("\n")

    serialized = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True).rstrip()
    return f"---\n{serialized}\n---\n{body.lstrip()}"


def _normalize_body(body: str, skill_name: str) -> str:
    body = body.replace("$CLAUDE_PLUGIN_ROOT", "$SKILL_ROOT")
    if skill_name == "hatch-pet":
        body = body.replace("${CODEX_HOME:-$HOME/.codex}/skills/.system/imagegen/SKILL.md", "the image-generation tool's instructions")
        body = body.replace("${CODEX_HOME:-$HOME/.codex}/skills/hatch-pet", "$SKILL_ROOT")
        body = body.replace("${CODEX_HOME:-$HOME/.codex}/generated_images", "$GENERATED_IMAGES_DIR")
        body = body.replace("$CODEX_HOME/generated_images", "$GENERATED_IMAGES_DIR")
        body = body.replace("${CODEX_HOME:-$HOME/.codex}/pets", "${PET_OUTPUT_DIR:-./artifacts/pets}")
        body = body.replace("$CODEX_HOME/pets", "${PET_OUTPUT_DIR:-./artifacts/pets}")
        body = body.replace(
            "Package output is written outside the run directory by default. If `CODEX_HOME` is set, use it; otherwise use `$HOME/.codex`.",
            "Set `PET_OUTPUT_DIR` to a writable local artifact directory; `./artifacts/pets` is the default.",
        )
        body = body.replace("`$imagegen`", "`image-generation tool`")
        body = body.replace("$imagegen", "image-generation tool")
        body = body.replace("the active runtime's image-generation capability", "available image-generation tool")
        body = body.replace("the active runtime's image-generation instructions", "image-generation tool instructions")
        body = body.replace("The built-in `available image-generation tool` path stores generated PNG bytes", "An image-generation tool may store generated PNG bytes")
        body = body.replace("the built-in `image_gen` path", "the image generator's built-in path")
        body = body.replace("Do not wrap prompts in the generic `available image-generation tool` shared prompt schema.", "Use the prompt schema required by the available image-generation tool.")
        body = body.replace("Codex needs approval, help, or user input", "the user must review, help, or provide input")
        body = body.replace("the Codex app state contract", "the target animation state contract")
        body = body.replace("the Codex app", "the target pet application")
        body = body.replace("run a lightweight discovery subagent before preparing the pet run", "perform lightweight source discovery before preparing the pet run, delegating only if the active runtime supports it")
        body = body.replace(
            "Use an image-generation capability exposed by the active runtime for base art, animation rows, or repairs. Follow that capability's instructions and approval rules. If none is available, ask for source artwork and continue with deterministic sprite-sheet operations when possible.",
            "Use an available image-generation tool for base art, animation rows, or repairs. Follow its instructions and approval rules. If none is available, ask for source artwork and continue with deterministic sprite-sheet operations when possible.",
        )
        body = body.replace("one lightweight generation worker per visual job", "one isolated generation job per visual output when delegation is available; otherwise run jobs sequentially")
        body = body.replace("The parent must not open every generated PNG visually.", "The primary agent should avoid opening every generated image individually.")
        body = body.replace("For storage-sensitive full runs, ask the user whether to use the `available image-generation tool` CLI fallback when available. That path requires local API credentials and explicit user confirmation, but it can avoid built-in image payloads being embedded in rollout events.", "For storage-sensitive runs, use a local generation tool only when it is available and authorized; account credentials remain in the host environment.")
    elif skill_name not in {"skill-host-compat", "migrate-to-codex"}:
        body = body.replace(
            'export CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"',
            'export SKILLS_ROOT="${SKILLS_ROOT:-$HOME/.agents/skills}"',
        )
        body = body.replace("${CODEX_HOME:-$HOME/.codex}/skills/", "${SKILLS_ROOT:-$HOME/.agents/skills}/")
        body = body.replace("${CODEX_HOME:-$HOME/.codex}", "${SKILLS_ROOT:-$HOME/.agents/skills}")
        body = body.replace("$CODEX_HOME/skills/", "$SKILLS_ROOT/")
        body = body.replace("$CODEX_HOME", "$SKILLS_ROOT")
        body = body.replace("~/.codex/skills", "~/.agents/skills")
        body = body.replace("~/.codex", "~/.agents")
        body = body.replace("$ARGUMENTS", "the user's request")
    if skill_name == "hatch-pet":
        body = body.replace("Codex-compatible animated pet", "portable animated pet sprite sheet")
        body = body.replace("Codex-compatible pet", "portable pet")
        body = body.replace("Codex pet workflow", "portable pet asset workflow")
        body = body.replace("Codex app contract currently uses all 9 states", "The animation format uses nine states")
        body = body.replace("The The animation format", "The animation format")
        body = body.replace("Use lightweight subagents for image-heavy work by default.", "Use lightweight delegated workers for image-heavy work when the active runtime supports delegation; otherwise process jobs sequentially.")
        body = body.replace("one selected image, keeps contact-sheet vision payloads out of the parent thread", "one selected image, and keeps contact-sheet vision payloads out of the primary thread")

    if skill_name in AGENT_WORDING_SKILLS:
        body = re.sub(r"\bClaude Code\b", "agent runtime", body, flags=re.IGNORECASE)
        body = re.sub(r"\bClaude\b", "agent", body, flags=re.IGNORECASE)

    if skill_name == "deep-research":
        body = body.replace("Claude Code's Task tool", "the active runtime's agent-delegation capability")
    if skill_name == "browser-testing-with-devtools":
        body = body.replace("your project's `.mcp.json` or Claude Code settings", "the active runtime's documented MCP configuration")
    if skill_name == "plan-canvas":
        body = body.replace("`.claude/plans/*.plan.md`", "a plan artifact in the project")
        body = body.replace("node \"$SKILL_ROOT/scripts/plan-canvas.js\"", "node \"$SKILL_ROOT/scripts/plan-canvas.js\"")
    if skill_name == "video-editing":
        body = body.replace("Use Claude Code or Codex to:", "Use a coding agent with the required media tools to:")
    return body


def sync_catalog(repo_root: Path, manifest_path: Path, expected_count: int = 150) -> int:
    repo_root = repo_root.resolve()
    manifest_path = manifest_path.resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sources = manifest.get("sources")
    skills = manifest.get("skills")
    if not isinstance(sources, dict) or not isinstance(skills, list):
        raise ValueError("manifest must contain a source map and a skill list")
    if len(skills) != expected_count:
        raise ValueError(f"manifest must map exactly {expected_count} skills, found {len(skills)}")

    names = [entry.get("name") for entry in skills]
    if len(set(names)) != len(names):
        raise ValueError("manifest contains duplicate skill names")

    destination = repo_root / "skills"
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".skills-sync-", dir=destination.parent))
    updated_commits: dict[str, str] = {}
    try:
        for entry in sorted(skills, key=lambda item: item["name"]):
            name, source_key, source_path = entry.get("name"), entry.get("source"), entry.get("path")
            if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
                raise ValueError(f"invalid skill name in manifest: {name!r}")
            if source_key not in sources or not isinstance(source_path, str):
                raise ValueError(f"invalid source mapping for {name}")
            source_root = (repo_root / sources[source_key]["path"]).resolve()
            source_skill = (source_root / source_path).resolve()
            if source_root not in source_skill.parents:
                raise ValueError(f"source path escapes repository for {name}: {source_path}")
            if not (source_skill / "SKILL.md").is_file():
                raise FileNotFoundError(f"missing source SKILL.md for {name}: {source_skill}")

            target = staging / name
            shutil.copytree(source_skill, target, symlinks=True)
            skill_file = target / "SKILL.md"
            skill_file.write_text(normalize_skill(skill_file.read_text(encoding="utf-8"), name), encoding="utf-8")

        for key, source in sources.items():
            module = (repo_root / source["path"]).resolve()
            result = subprocess.run(
                ["git", "-C", str(module), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            )
            updated_commits[key] = result.stdout.strip()

        if destination.exists():
            previous = destination.parent / f".{destination.name}-sync-previous"
            if previous.exists():
                shutil.rmtree(previous)
            os.replace(destination, previous)
            os.replace(staging, destination)
            shutil.rmtree(previous)
        else:
            os.replace(staging, destination)

        for key, commit in updated_commits.items():
            sources[key]["commit"] = commit
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return len(skills)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--manifest", type=Path, default=None)
    parser.add_argument("--expected-count", type=int, default=150)
    args = parser.parse_args()
    manifest = args.manifest or (args.root / "skill-sources.json")
    count = sync_catalog(args.root, manifest, expected_count=args.expected_count)
    print(f"Synchronized {count} skills from pinned submodules into {args.root / 'skills'}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
