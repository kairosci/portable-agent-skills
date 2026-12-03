# Agent-agnostic skills design

## Intent

Make the private `kairosci/skills` catalog contain exactly 150 usable Agent Skills, keep upstream repositories as Git submodules, and make the same checked-out skill content available to Codex, OpenCode, Antigravity (`agy`), Claude Code, Mistral Vibe, and other Agent Skills clients.

## Requirements

- Each catalog entry is a directory with a `SKILL.md` using the portable Agent Skills fields and format.
- The catalog count is exactly 150, including 15 additions from Anthropic's open skills collection.
- Upstream collections are pinned as submodules. One submodule represents one upstream repository because Git submodules pin repositories, not subdirectories.
- A repeatable update command refreshes submodule pins, rebuilds the canonical catalog, validates it, and updates local runtime links.
- Tool-specific workflows check actual session capabilities, map equivalent tools where possible, and report unavailable integrations honestly.
- Local links point to the canonical catalog so updates in the checkout become active without maintaining separate copies per runtime.
- Keep upstream attribution and source commit/path for every skill.

## Architecture

Use a private superproject with source repositories under `sources/`, a JSON manifest mapping each skill to a source subdirectory, and a canonical `skills/` catalog generated from those pinned sources. The sync process applies a small portability normalization to frontmatter and adds a shared cross-agent execution contract. Runtime setup links the canonical catalog into each host's documented global skills location; Codex's existing `.system` and Omarchy entries remain intact.

## Portability boundary

The Agent Skills format standardizes discovery files and metadata; it cannot provide connectors, permissions, desktop access, credentials, or CLI programs that a host does not have. Skills must map requested actions to capabilities available in the active runtime, use an equivalent or fallback when possible, and stop with a precise limitation when a required capability is absent.

## Approaches considered

- **One submodule for each skill:** unavailable for skills stored as subdirectories of collection repositories; submodules can point only to repository commits.
- **One submodule per upstream repository plus generated canonical catalog:** chosen because it preserves upstream provenance, supports exact pinned versions, allows portable overlays, and can link one live catalog into each runtime.
- **Vendored copies only:** rejected because upstream pins and update provenance would be lost.

## Scope decisions

- The 15 additions are portable task skills from `anthropics/skills`; provider-branded examples will be generalized where they describe an AI host rather than the task's subject matter.
- Provider-specific files such as `agents/openai.yaml` remain optional extensions and do not control the portable `SKILL.md` behavior.
- Updates are explicit through one script; the linked local installation reflects those updates immediately. No background polling or automatic pushing is configured.
