# Agent skills implementation record

## Result

The public catalog contains 200 normalized Agent Skills backed by eight Git submodules. Each skill maps to its upstream folder and pinned commit in `skill-sources.json`. The catalog is generated, source-checked, and portability-checked by the repository scripts.

The default profile exposes 43 software-development and security skills. Optional groups add design, cloud, data and AI, research, documents, integrations, product, and creative workflows. Group selection is additive, persistent across updates, and materialized as symlinks for native agent directories found through mise plus a shared active cache.

The `skills-on` and `skills-off` commands and their small adapters route `/on <groups>` and `/off <groups>` through Omarchy's shared agent instructions. Codex also accepts `$on <groups>` and `$off <groups>`. Other agents can use the shell commands directly when their slash-command syntax differs.

## Verification

`./scripts/update-skills.sh --pinned` rebuilds from the recorded submodule commits, validates all 200 source mappings and portable skill files, validates profile membership, runs the portability test suite, and refreshes the selected profile.

The GitHub Actions validation workflow checks the same catalog and profile invariants on `main`. The weekly refresh workflow opens a pull request for upstream pin changes so they can be reviewed before merging.
