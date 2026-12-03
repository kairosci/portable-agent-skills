# Kairosci Agent Skills

Private catalog of 200 portable Agent Skills, normalized from six upstream Git repositories. The shared `skills/<name>/SKILL.md` format follows the open Agent Skills convention and is designed to work across Codex, OpenCode, Antigravity, Claude Code, Mistral Vibe, and compatible clients.

## Install and update

```bash
./scripts/install-skills.sh
./scripts/update-skills.sh            # advance sources to their configured upstream branches
./scripts/update-skills.sh --pinned   # restore the source commits recorded in this repository
```

The installer links each host's skill directories to this checkout, so regenerated skills are immediately visible there. Existing skill directories are preserved under `~/.local/state/kairosci-skills-backup/` before links replace them. Unrelated paths are never overwritten. The shared Agent Skills directory is `~/.agents/skills`; host-specific directories are linked where the client expects them.

## Sources and portability

Upstreams are Git submodules under `sources/`. Git pins each complete upstream repository; `skill-sources.json` maps the selected skill directories and records the exact commits. Run the updater after an upstream change to refresh those pins, normalize the catalog, validate it, and update local links. Commit the generated catalog, manifest, and changed submodule pointers to record a reproducible update.

`skills/` is the canonical generated catalog. The normalizer removes host-only frontmatter controls, preserves invocation intent in the skill text, and adds cross-agent capability-mapping guidance. A skill may still need a service connector, local command, permission, credential, or other capability provided by the target runtime; portability cannot create those integrations.

## Validate

```bash
python3 scripts/validate_portability.py skills --expected-count 200
python3 tests/test_portability.py
```

Upstream repository URLs, source directories, and pinned commits are listed in [SOURCES.md](SOURCES.md).
