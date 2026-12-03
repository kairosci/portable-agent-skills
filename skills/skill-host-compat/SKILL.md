---
name: skill-host-compat
description: Use when checking that an Agent Skill follows the open format and adapts
  its workflow to different agent runtimes.
---
# Agent Skill Compatibility


## Cross-agent execution

- Use only capabilities exposed by the active runtime. Check its available tool descriptions, command help, configured connectors, permissions, and user-provided files before using a named capability.
- Map each requested action to an available equivalent while preserving the skill's intent, scope, and authorization boundaries. Treat host-specific tool names, slash commands, environment variables, and approval syntax in examples as labels for capabilities, not as universal APIs.
- Resolve bundled references and scripts relative to this skill directory. Use `SKILL_ROOT` only as a placeholder for the resolved directory containing this file; check prerequisites, then use an interpreter or command available in the active environment.
- If a required connector, permission, or runtime feature is missing, use a supported fallback or ask for the needed input. State the limitation and never claim an action or verification that did not occur.
- Do not assume a particular model provider, invocation syntax, subagent API, or permission model.

## Purpose

Check whether a skill can be discovered and followed by clients that implement the Agent Skills format, including Codex, OpenCode, Antigravity, Claude Code, and Mistral Vibe.

## Validation

From the repository root, run:

```bash
python3 scripts/validate_portability.py skills --expected-count 200
```

Review every finding. Keep `SKILL.md` frontmatter within the Agent Skills fields, use a `name` that matches its directory, and make any external tool or service dependency explicit. Provider-specific files may be retained as optional adapters when the portable skill body does not depend on them.

## Runtime review

For each workflow, identify the requested capability separately from the example tool used to provide it. Check the active runtime's tools, permissions, configured connectors, local commands, and file access. State a fallback or exact limitation when a capability is unavailable. Do not promise that a skill can create an integration, credential, desktop action, or permission the runtime does not expose.
