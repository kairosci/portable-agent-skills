# Agent skills catalog

## Purpose

Maintain a public catalog of 200 portable Agent Skills, keep each upstream repository pinned as a Git submodule, and make selected groups available to coding agents without loading the full catalog by default.

## Structure

The `sources/` directory contains one submodule per upstream repository. Git submodules pin repositories, not individual folders, so `skill-sources.json` maps each of the 200 skill names to its source folder and pinned commit. `scripts/sync_skills.py` creates the normalized `skills/` catalog from those mappings and applies the shared runtime-capability guidance.

Each skill uses the open `SKILL.md` format. Its instructions can describe a workflow, but cannot supply tools, permissions, credentials, or integrations that the active agent does not expose. Workflows must use the active runtime's available capabilities, choose a supported equivalent, or state the exact limitation.

## Installation and updates

The default `software-development` profile contains 43 skills, including security. Optional profiles add design, cloud, data and AI, research, documents, integrations, product, or creative workflows. Profiles are additive and resolve to one set of skill links, so overlapping groups do not create duplicate paths.

The installer uses mise to find native skill directories. It also maintains a shared active cache and the `skills-on` and `skills-off` commands, which Omarchy exposes through the common `~/.agents/AGENTS.md` instructions. Agents without native Agent Skills discovery can read only the matching active `SKILL.md` when a task needs it.

`scripts/update-skills.sh --latest` advances upstream pins, rebuilds and validates the catalog, and refreshes the selected profile. The scheduled GitHub workflow opens a review pull request; it never pushes upstream changes directly to `main`.

## Repository invariants

- The catalog contains exactly 200 skills.
- Every catalog skill maps to one pinned source folder in a registered submodule.
- Every skill passes the portable frontmatter and runtime-capability checks.
- The default development profile includes every skill in the security profile.
- Profile selection never removes the source-pinned catalog; it controls only active links and the shared cache.
