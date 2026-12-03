---
name: article-writing
description: Write articles, guides, blog posts, tutorials, newsletter issues, and
  other long-form content in a distinctive voice derived from supplied examples or
  brand guidance. Use when the user wants polished written content longer than a paragraph,
  especially when voice consistency, structure, and credibility matter.
license: MIT
---
# Article Writing


## Cross-agent execution

- Use only capabilities exposed by the active runtime. Check its available tool descriptions, command help, configured connectors, permissions, and user-provided files before using a named capability.
- Map each requested action to an available equivalent while preserving the skill's intent, scope, and authorization boundaries. Treat host-specific tool names, slash commands, environment variables, and approval syntax in examples as labels for capabilities, not as universal APIs.
- Resolve bundled references and scripts relative to this skill directory. Use `SKILL_ROOT` only as a placeholder for the resolved directory containing this file; check prerequisites, then use an interpreter or command available in the active environment.
- If a required connector, permission, or runtime feature is missing, use a supported fallback or ask for the needed input. State the limitation and never claim an action or verification that did not occur.
- Do not assume a particular model provider, invocation syntax, subagent API, or permission model.

Write long-form content that sounds like an actual person with a point of view, not an LLM smoothing itself into paste.

## When to Activate

- drafting blog posts, essays, launch posts, guides, tutorials, or newsletter issues
- turning notes, transcripts, or research into polished articles
- matching an existing founder, operator, or brand voice from examples
- tightening structure, pacing, and evidence in already-written long-form copy

## Core Rules

1. Lead with the concrete thing: artifact, example, output, anecdote, number, screenshot, or code.
2. Explain after the example, not before.
3. Keep sentences tight unless the source voice is intentionally expansive.
4. Use proof instead of adjectives.
5. Never invent facts, credibility, or customer evidence.

## Voice Handling

If the user wants a specific voice, run `brand-voice` first and reuse its `VOICE PROFILE`.
Do not duplicate a second style-analysis pass here unless the user explicitly asks for one.

If no voice references are given, default to a sharp operator voice: concrete, unsentimental, useful.

## Banned Patterns

Delete and rewrite any of these:
- "In today's rapidly evolving landscape"
- "game-changer", "cutting-edge", "revolutionary"
- "here's why this matters" as a standalone bridge
- fake vulnerability arcs
- a closing question added only to juice engagement
- biography padding that does not move the argument
- generic AI throat-clearing that delays the point

## Writing Process

1. Clarify the audience and purpose.
2. Build a hard outline with one job per section.
3. Start sections with proof, artifact, conflict, or example.
4. Expand only where the next sentence earns space.
5. Cut anything that sounds templated, overexplained, or self-congratulatory.

## Structure Guidance

### Technical Guides

- open with what the reader gets
- use code, commands, screenshots, or concrete output in major sections
- end with actionable takeaways, not a soft recap

### Essays / Opinion

- start with tension, contradiction, or a specific observation
- keep one argument thread per section
- make opinions answer to evidence

### Newsletters

- keep the first screen doing real work
- do not front-load diary filler
- use section labels only when they improve scanability

## Quality Gate

Before delivering:
- factual claims are backed by provided sources
- generic AI transitions are gone
- the voice matches the supplied examples or the agreed `VOICE PROFILE`
- every section adds something new
- formatting matches the intended medium
