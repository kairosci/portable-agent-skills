---
name: "off"
description: Disable one or more active skill groups across installed coding agents. Use when the user invokes /off, $off, or asks to deactivate skill groups.
---

# Disable skill groups

Run `"$HOME/.local/bin/skills-off" --list` when the user does not name a group. Otherwise pass every named group to `"$HOME/.local/bin/skills-off"`, separated by spaces. The command removes the groups from the persistent selection, updates the shared skill cache, and refreshes native skill folders found through mise. Multiple groups can be disabled in one call, for example `skills-off design cloud`.

`developer` and `security` refer to the same group, so disabling either turns off both. `all` disables the complete catalog. If the selection becomes empty, no catalog skills remain active. When groups overlap, disabling one adds an exclusion so its skills are removed even if another selected group includes them; enabling that group again removes its exclusion.

This changes skill availability, not the model or agent. The active client may need to reload its skill list or start a new conversation.
