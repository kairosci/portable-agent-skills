# Portable Agent Skills

Portable Agent Skills is a curated, version-pinned catalog of 200 Agent Skills for Codex, Claude Code, OpenCode, Antigravity, Gemini CLI, Mistral Vibe, and compatible agents. Each catalog entry follows the shared `SKILL.md` format, maps to an exact folder in an upstream repository, and includes guidance for adapting its workflow to the active agent.

## Install

Clone the repository with its upstream sources, then run the installer. It uses mise to detect installed agents and enables the software-development profile, including security, by default.

```sh
git clone --recurse-submodules https://github.com/kairosci/portable-agent-skills.git
cd portable-agent-skills
./scripts/install-skills.sh
```

The installer keeps the complete catalog in the checkout and links only the selected skills into detected agent directories. It also maintains a shared active cache for agents that need a common skill location. Skills provide instructions and supporting files; they do not grant credentials, tools, permissions, or service integrations.

## Select skill groups

Profiles keep routine context focused. The default `developer` profile includes software development and security. Other groups cover design, cloud, data and AI, research, documentation, integrations, product, and creative work. Enable or disable several groups in one command. Groups can be combined; overlapping skills are linked only once.

Use `/on docs` or `$on docs` in Codex to add documentation skills. Use `/off design cloud` or `$off design cloud` to remove groups. The shell commands `skills-on` and `skills-off` provide the same controls. Selection persists in `~/.config/agent-skills/profile` and is preserved by catalog updates. See [agent compatibility](docs/agent-compatibility.md) for runtime-specific invocation details.

## Sources and updates

Git submodules pin upstream repositories, not individual folders. The `sources/` directory therefore contains one submodule for each of the eight upstream repositories, while `skill-sources.json` maps every catalog skill to its source folder and pinned commit. The normalized `skills/` catalog is generated from those mappings by `scripts/sync_skills.py`.

Run `./scripts/update-skills.sh --pinned` to rebuild from the recorded commits and validate the catalog. Run `./scripts/update-skills.sh --latest` to advance the upstream pins, regenerate the catalog, validate it, and refresh the selected profile. The scheduled GitHub Actions workflow opens a pull request for upstream updates; it does not push changes directly to `main`. CI validates source mappings, profile membership, portability, and the catalog count on every push and pull request.

Each skill remains subject to its upstream license and attribution terms. This repository does not replace those terms with a single license for the combined catalog. Check the source repository and any license file included with a skill before redistributing it.
