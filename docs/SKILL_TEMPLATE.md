# Skill template

Every skill in this pack is one folder, `skills/<kebab-case-name>/SKILL.md`, with the same section layout. Copy the skeleton below, delete the guidance comments and fill it in. Optional longer material goes in `skills/<name>/references/`.

## Rules

- `name` equals the folder name. Lowercase letters, digits and hyphens only.
- `description` is one line and starts with **"Use when"**. It names the trigger (the task, engine or language), what the skill covers, and any warning the agent must see before it starts (for example a licensing caveat). Keep it under 1,024 characters.
- Every fact that can go stale (version, flag, API name, number, price, license) is checked against upstream source, a release tag or the docs, and gets a source link. If you cannot confirm it, write **unverified** next to it.
- If a step was reconstructed instead of run, label it at the top of the skill and at the step.
- Code samples are short and cite the upstream file they come from. They stay under the upstream license.
- No secrets, API keys, personal details or private URLs.
- Sections may be renamed slightly to fit the library (for example "Install and build"), and extra sections are fine, but keep this order and do not drop a required one.

## Skeleton

```markdown
---
name: example-library
description: Use when <task or trigger, engine/language>, <what the skill covers>, via <library>. <Optional: one warning to read first.>
---

# Example library

One or two sentences: what it is and what problem it solves.

| | |
| --- | --- |
| Upstream | <repo URL> |
| License | <SPDX id, and any exceptions> |
| Latest release | <version> (<date>) |
| Platforms | <OS / engines / languages> |

## When to use

- <situation where this is the right tool>

## When not to use

- <situation where it is not, and the alternative (link the other skill if it exists)>

## Install

<Copy-paste install or build steps, tested or taken from upstream docs.>

## Minimal integration

<The smallest working sample. Cite the upstream file it is adapted from.>

## Key concepts and API

<The handful of types, functions, settings or commands an agent needs.>

## Performance tips

<From upstream docs, with sources.>

## Common pitfalls

<Things that fail silently or waste time.>

## Verification

<How to prove the integration works: a command, a test, an expected output.>

## Sources

- <links to the upstream docs, files and release pages used>

## Related skills

Before: [<skill>](../<skill>/SKILL.md). Next: [<skill>](../<skill>/SKILL.md). See also: [<skill>](../<skill>/SKILL.md).
```

## Required sections

| Section | Required | Notes |
| --- | --- | --- |
| Frontmatter (`name`, `description`) | Yes | See rules above |
| Intro and facts table | Yes | Upstream, license, version with date, platforms |
| When to use / When not to use | Yes | Name alternatives |
| Install | Yes | Tested or from upstream docs |
| Minimal integration | Yes | Sample with its source |
| Key concepts and API | Yes | Names checked against upstream |
| Performance tips | Yes | |
| Common pitfalls | Yes | |
| Verification | Yes | |
| Sources | Yes | |
| Related skills | Yes | Last section. Link the skills before and after it in the chain, and close neighbours |

The router, [`game-tech-router`](../skills/game-tech-router/SKILL.md), and the reconstructed [`multiview-ai-texture-projection`](../skills/multiview-ai-texture-projection/SKILL.md) use their own section layouts, because they route and describe a procedure rather than integrate one library.
