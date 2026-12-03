# Agent profile switcher

The profile switcher enables and disables skill groups. `/on design cloud` adds design and cloud; `/off design cloud` removes them in one call. It does not change the selected model or agent. The `on` and `off` adapters are outside the 200 source-pinned catalog entries.

The shared commands are `skills-on <group> [group ...]` and `skills-off <group> [group ...]`. They store the selection in `~/.config/agent-skills/profile`, update the active skill cache in `~/.config/agent-skills/active`, and refresh the native skill folders found through mise. Both accept multiple groups in one call. The cache lets agents without native Agent Skills support read only the matching `SKILL.md` and its references when needed.

## Groups

`developer` is the default and includes software development and security. `security` is an alias for the same base profile. `design` enables Figma, interface design, visual systems, and design tools. `cloud` covers cloud platforms and deployment; `data-ai` covers data platforms, machine learning, and Hugging Face. `research` enables technical, market, and competitive research. `docs` covers documentation and office files. `integrations` enables MCP, GitHub, Figma, Notion, Linear, Sentry, and service integrations. `product` covers product discovery, positioning, and investor materials. `creative` enables writing, brand, marketing, presentations, and media. `all` loads every catalog skill. `skills-off all` disables the catalog. Exclusions remove overlapping skills too and persist until that group is enabled again.

Groups overlap where a skill serves more than one area. Enabling several creates one union of skill links, so a skill appears once even when it belongs to multiple groups.

## Invoke it

The managed `~/.agents/AGENTS.md` instructions make `/on <groups>` and `/off <groups>` available across Omarchy's installed coding agents, including clients that do not implement a custom slash-command API. Agents with native Agent Skills support can invoke the shared `on` and `off` skills from their picker. Codex uses `$on <groups>` and `$off <groups>` because its custom skills are selected with `$`, not registered as arbitrary slash commands. If a client cannot load the shared instructions, run `~/.local/bin/skills-on <groups>` or `~/.local/bin/skills-off <groups>` in its shell.

Examples:

```text
/on design
/on cloud data-ai
/on docs integrations research
/off design cloud
```

The command updates files immediately. Most clients pick up the next skill scan automatically; otherwise reload their skills or begin a new conversation.

## Omarchy CLI agents

The local Omarchy `omarchy install ai cli` command accepts these 19 agent IDs and package mappings: `agy` (`antigravity-cli`), `amp` (`amp-cli`), `claude` (`claude-code`), `codex` (`openai-codex`), `copilot` (`github-copilot-cli`), `crush` (`crush-bin`), `cursor-agent` (`cursor-cli`), `dsh` (`deepseek-dsh`), `devin` (`devin-cli`), `freebuff` (`freebuff`), `grok` (`grok-cli`), `kilo` (`kilocode-cli`), `kimi` (`kimi-code`), `mcode` (`minimax-code`), `muse` (`muse-code`), `omp` (`oh-my-pi`), `opencode` (`opencode`), `ori` (`openrouter-ori`), and `qwen` (`qwen-code`).

Omarchy links `~/.agents/AGENTS.md` into its coding-agent harnesses, so the `/on` route and shell fallback are available independently of which agent is installed. Agents that implement Agent Skills can load the `on` skill directly. Other clients use the shared instructions and active skill cache without needing a native plugin format. Runtime-specific skill discovery can require a reload or a new conversation.

The group switcher does not install agents or select models. It changes the skill profile and updates the skill locations supported by the current installation.
