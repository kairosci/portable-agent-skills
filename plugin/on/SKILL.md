---
name: "on"
description: Enable additional skill groups across the installed coding agents. Use only when the user invokes /on, $on, or asks to activate a skill group.
---

# Enable skill groups

Run `"$HOME/.local/bin/skills-on" --list` when the user does not name a group. Otherwise pass each named group to `"$HOME/.local/bin/skills-on"`, separated by spaces. The command adds groups to the current selection, validates them, updates the shared skill cache, and refreshes native skill folders found through mise. Omarchy agents can call it through the shared `~/.agents/AGENTS.md` instructions.

Use `developer` for software development and security, `cloud` for cloud platforms, `data-ai` for data and machine learning, `design` for Figma and visual design, `research` for research, `docs` for documentation and office files, `integrations` for MCP and connected services, `product` for product and market work, `creative` for content and media, and `all` for the full catalog. Multiple groups can be enabled in one call, such as `skills-on design cloud`.

Do not treat this command as a model selector. A profile change updates skill links on disk; the active client may need its skill list reloaded or a new conversation before the additions appear.
