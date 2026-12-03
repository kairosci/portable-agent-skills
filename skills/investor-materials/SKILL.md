---
name: investor-materials
description: Create and update pitch decks, one-pagers, investor memos, accelerator
  applications, financial models, and fundraising materials. Use when the user needs
  investor-facing documents, projections, use-of-funds tables, milestone plans, or
  materials that must stay internally consistent across multiple fundraising assets.
license: MIT
---
# Investor Materials


## Cross-agent execution

- Use only capabilities exposed by the active runtime. Check its available tool descriptions, command help, configured connectors, permissions, and user-provided files before using a named capability.
- Map each requested action to an available equivalent while preserving the skill's intent, scope, and authorization boundaries. Treat host-specific tool names, slash commands, environment variables, and approval syntax in examples as labels for capabilities, not as universal APIs.
- Resolve bundled references and scripts relative to this skill directory. Use `SKILL_ROOT` only as a placeholder for the resolved directory containing this file; check prerequisites, then use an interpreter or command available in the active environment.
- If a required connector, permission, or runtime feature is missing, use a supported fallback or ask for the needed input. State the limitation and never claim an action or verification that did not occur.
- Do not assume a particular model provider, invocation syntax, subagent API, or permission model.

Build investor-facing materials that are consistent, credible, and easy to defend.

## When to Activate

- creating or revising a pitch deck
- writing an investor memo or one-pager
- building a financial model, milestone plan, or use-of-funds table
- answering accelerator or incubator application questions
- aligning multiple fundraising docs around one source of truth

## Golden Rule

All investor materials must agree with each other.

Create or confirm a single source of truth before writing:
- traction metrics
- pricing and revenue assumptions
- raise size and instrument
- use of funds
- team bios and titles
- milestones and timelines

If conflicting numbers appear, stop and resolve them before drafting.

## Core Workflow

1. inventory the canonical facts
2. identify missing assumptions
3. choose the asset type
4. draft the asset with explicit logic
5. cross-check every number against the source of truth

## Asset Guidance

### Pitch Deck
Recommended flow:
1. company + wedge
2. problem
3. solution
4. product / demo
5. market
6. business model
7. traction
8. team
9. competition / differentiation
10. ask
11. use of funds / milestones
12. appendix

If the user wants a web-native deck, pair this skill with `frontend-slides`.

### One-Pager / Memo
- state what the company does in one clean sentence
- show why now
- include traction and proof points early
- make the ask precise
- keep claims easy to verify

### Financial Model
Include:
- explicit assumptions
- bear / base / bull cases when useful
- clean layer-by-layer revenue logic
- milestone-linked spending
- sensitivity analysis where the decision hinges on assumptions

### Accelerator Applications
- answer the exact question asked
- prioritize traction, insight, and team advantage
- avoid puffery
- keep internal metrics consistent with the deck and model

## Red Flags to Avoid

- unverifiable claims
- fuzzy market sizing without assumptions
- inconsistent team roles or titles
- revenue math that does not sum cleanly
- inflated certainty where assumptions are fragile

## Quality Gate

Before delivering:
- every number matches the current source of truth
- use of funds and revenue layers sum correctly
- assumptions are visible, not buried
- the story is clear without hype language
- the final asset is defensible in a partner meeting
