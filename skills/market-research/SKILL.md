---
name: market-research
description: Conduct market research, competitive analysis, investor due diligence,
  and industry intelligence with source attribution and decision-oriented summaries.
  Use when the user wants market sizing, competitor comparisons, fund research, technology
  scans, or research that informs business decisions.
license: MIT
---
# Market Research


## Cross-agent execution

- Use only capabilities exposed by the active runtime. Check its available tool descriptions, command help, configured connectors, permissions, and user-provided files before using a named capability.
- Map each requested action to an available equivalent while preserving the skill's intent, scope, and authorization boundaries. Treat host-specific tool names, slash commands, environment variables, and approval syntax in examples as labels for capabilities, not as universal APIs.
- Resolve bundled references and scripts relative to this skill directory. Use `SKILL_ROOT` only as a placeholder for the resolved directory containing this file; check prerequisites, then use an interpreter or command available in the active environment.
- If a required connector, permission, or runtime feature is missing, use a supported fallback or ask for the needed input. State the limitation and never claim an action or verification that did not occur.
- Do not assume a particular model provider, invocation syntax, subagent API, or permission model.

Produce research that supports decisions, not research theater.

## When to Activate

- researching a market, category, company, investor, or technology trend
- building TAM/SAM/SOM estimates
- comparing competitors or adjacent products
- preparing investor dossiers before outreach
- pressure-testing a thesis before building, funding, or entering a market

## Research Standards

1. Every important claim needs a source.
2. Prefer recent data and call out stale data.
3. Include contrarian evidence and downside cases.
4. Translate findings into a decision, not just a summary.
5. Separate fact, inference, and recommendation clearly.

## Common Research Modes

### Investor / Fund Diligence
Collect:
- fund size, stage, and typical check size
- relevant portfolio companies
- public thesis and recent activity
- reasons the fund is or is not a fit
- any obvious red flags or mismatches

### Competitive Analysis
Collect:
- product reality, not marketing copy
- funding and investor history if public
- traction metrics if public
- distribution and pricing clues
- strengths, weaknesses, and positioning gaps

### Market Sizing
Use:
- top-down estimates from reports or public datasets
- bottom-up sanity checks from realistic customer acquisition assumptions
- explicit assumptions for every leap in logic

### Technology / Vendor Research
Collect:
- how it works
- trade-offs and adoption signals
- integration complexity
- lock-in, security, compliance, and operational risk

## Output Format

Default structure:
1. executive summary
2. key findings
3. implications
4. risks and caveats
5. recommendation
6. sources

## Quality Gate

Before delivering:
- all numbers are sourced or labeled as estimates
- old data is flagged
- the recommendation follows from the evidence
- risks and counterarguments are included
- the output makes a decision easier
