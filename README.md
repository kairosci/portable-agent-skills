# Kairosci Agent Skills

This private repository contains 200 portable Agent Skills for Codex, OpenCode, Antigravity, Mistral Vibe, Claude Code, and compatible clients. Each skill uses the shared `SKILL.md` format, maps to a pinned upstream folder, and adapts its workflow to the capabilities available in the active agent.

Git submodules point to repositories rather than individual directories. The `sources/` directory therefore pins each original upstream repository once, while `skill-sources.json` maps every skill to its exact source folder and commit. The normalized `skills/` directory is generated from those pinned sources and carries the portable metadata and cross-agent execution guidance.

Run `./scripts/update-skills.sh --latest` to bump upstream submodules, regenerate and validate the 200 skills, and install them for the agents detected by mise. Run `./scripts/update-skills.sh --pinned` to restore the recorded source commits. The installed skill folders are symbolic links to this checkout, so an accepted catalog update becomes active immediately. Existing unrelated skill folders are preserved.

All 200 skills stay in the repository. To keep each agent's discovery metadata small, installation defaults to the `software-development` profile, which exposes 38 focused software engineering skills. Figma, design, cloud, security, and research skills stay inactive until selected. Enable an area with `./scripts/install-skills.sh --profile security`, `--profile cloud-ai`, `--profile creative`, or `--profile research`; combine profiles with commas, or use `--profile all` to expose all 200. The selection persists across updates in `~/.config/kairosci-skills/profile`. Run `./scripts/install-skills.sh --list-profiles` to see profile sizes. Profile membership is checked against the catalog in CI.

The GitHub Actions workflow validates every push and pull request. A weekly refresh workflow bumps upstream sources, regenerates the catalog, runs the same validations, and opens a pull request for review when changes are available. Review those changes before merging; an upstream update does not push directly to the primary branch.

A skill carries instructions and supporting files, not a missing connector, credential, tool, or permission. Each workflow must use the active agent's available capabilities and report a precise limitation when a required integration is absent. See [SOURCES.md](SOURCES.md) for the pinned upstream repositories and skill mappings.
