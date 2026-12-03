# Agent-agnostic skills Implementation Plan

> **For agentic workers:** Execute inline with superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish exactly 150 standard-format skills sourced from pinned upstream submodules and expose their active files to the user's agent runtimes through live symlinks.

**Architecture:** Keep upstream repositories under `sources/` as Git submodules. Generate a canonical `skills/<name>/` tree from a checked-in mapping, apply portable frontmatter and a capability-aware execution preamble, then link that one tree into each runtime's global skills directory.

**Tech Stack:** Git submodules, Python 3, PyYAML for portable YAML frontmatter parsing, POSIX shell.

**Spec:** `docs/superpowers/specs/2026-12-03-agent-agnostic-skills-design.md`

## Global Constraints

- Exactly 150 skills must be represented by `skills/*/SKILL.md`.
- Standard frontmatter fields are limited to `name`, `description`, `license`, `compatibility`, `metadata`, and `allowed-tools`.
- Every frontmatter `name` must match its skill directory and every skill must state the cross-agent capability adaptation contract.
- Upstream repositories must be Git submodules; their pinned commits and per-skill source paths must be recorded.
- Runtime links must be idempotent and preserve unrelated existing skill directories.
- A required integration must never be reported as completed when the active runtime lacks it.

## Review Focus

- Upstream layout changes — updater must fail clearly if a mapped skill directory or `SKILL.md` disappears.
- Existing runtime directories — installer must preserve unrelated skills and stop rather than replace an unowned non-empty path.
- Host extensions in frontmatter — normalize unsupported invocation controls into body instructions while preserving invocation intent.
- Missing runtime integrations — portability contract must request a capability-equivalent or report a limitation, not invent tool access.
- Pinned versus latest revisions — routine sync must be reproducible; an explicit update command may advance submodule pins.

### Task 1: Add portability audit tests and validator

**Files:**
- Create: `tests/test_portability.py`
- Create: `scripts/validate_portability.py`

- [ ] Write failing tests for malformed/missing frontmatter, host-only fields, non-matching names, missing cross-agent contract, and non-150 count.
- [ ] Run tests and confirm they fail because the validator is absent.
- [ ] Implement the validator and fixture support.
- [ ] Run tests and confirm all validator behavior passes.

### Task 2: Pin upstream sources and build a 150-skill mapping

**Files:**
- Modify: `.gitmodules`
- Create: `skill-sources.json`
- Create: `scripts/sync_skills.py`
- Modify: `skills/` canonical skill directories
- Modify: `SOURCES.md`

- [ ] Add submodules for OpenAI, ECC, Cloudflare, Addy Osmani, Matt Pocock, and Anthropic.
- [ ] Map the existing catalog and 15 portable Anthropic additions to exact source paths.
- [ ] Implement deterministic copy plus portability normalization from pinned sources.
- [ ] Run sync and verify exactly 150 canonical skills exist.

### Task 3: Normalize skills and prove portability invariants

**Files:**
- Modify: `skills/*/SKILL.md`
- Modify: `tests/test_portability.py`
- Modify: `README.md`

- [ ] Strip host-only frontmatter while preserving its intent in plain-language skill instructions.
- [ ] Add the same concise capability-mapping contract to each canonical skill.
- [ ] Generalize named AI-host references that are instructions about the executing agent; retain provider-specific content when it is the requested subject matter.
- [ ] Run the validator against the full catalog and run focused audits for client-only variables, tools, absolute skill paths, and executable examples.

### Task 4: Link runtimes and provide a single update path

**Files:**
- Create: `scripts/install-skills.sh`
- Create: `scripts/update-skills.sh`
- Modify: `.gitignore`, `README.md`

- [ ] Write tests or dry-run checks for an idempotent installer and safe preservation of existing skill paths.
- [ ] Link Codex's individual skill names plus `.agents/skills`, Claude Code, OpenCode, Antigravity IDE/CLI, and Vibe global locations to the canonical catalog.
- [ ] Implement update flow: advance submodules, sync canonical copies, validate, and refresh links.
- [ ] Run installer in dry-run and apply modes; verify all links resolve and all five named runtimes see the same 150 `SKILL.md` files.

### Task 5: Final verification and repository update

**Files:**
- Modify: `SOURCES.md` if pinned SHAs change

- [ ] Run the complete validation suite and ensure no generated copy differs from its pinned source except documented portability normalization.
- [ ] Verify `git status`, submodule pins, link targets, and private remote visibility.
- [ ] Commit the migration and push the feature branch; fast-forward `main` and push after reviewing the final diff.
