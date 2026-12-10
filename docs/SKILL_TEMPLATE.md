# Skill template

Every skill in this pack is one folder, `skills/<kebab-case-name>/SKILL.md`, with the same section layout. Copy the skeleton below, delete the guidance comments and fill it in. Optional longer material goes in `skills/<name>/references/`.

## Rules

- `name` equals the folder name. Lowercase letters, digits and hyphens only.
- `description` is one line and starts with **"Use when"**. Agents choose a skill from this line alone, so it names the trigger (the task, engine or language), the real file types, engines and error messages, what the skill covers, and any warning the agent must see first (for example a licensing caveat). It ends with a **"Not for X (use Y)"** clause naming the nearest sibling skill or "the engine built-in". Keep it to 300 characters or fewer (CI enforces this) with one "Not for" line, and no `: ` or ` #` so it stays a plain YAML value.
- The last two sections, **Example calls** and **Related skills**, are generated from [`graph.yaml`](../graph.yaml) by `python3 tools/generate.py`. Add the skill to `graph.yaml` instead of writing them by hand.
- Every fact that can go stale (version, flag, API name, number, price, license) is checked against upstream source, a release tag or the docs, and gets a source link. If you cannot confirm it, write **unverified** next to it.
- If a step was reconstructed instead of run, label it at the top of the skill and at the step.
- Code samples are short and cite the upstream file they come from. They stay under the upstream license.
- No secrets, API keys, personal details or private URLs.
- Sections may be renamed slightly to fit the library (for example "Install and build"), and extra sections are fine, but keep this order and do not drop a required one.

## Skeleton

```markdown
---
name: example-library
description: Use when <task or trigger, engine/language, file types, error messages>, <what the skill covers>, via <library>. <Optional warning.> Not for <near-miss case> (use <sibling-skill>).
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

## Example calls

<!-- BEGIN GENERATED: calls -->
<!-- END GENERATED: calls -->

## Related skills

<!-- BEGIN GENERATED: related -->
<!-- END GENERATED: related -->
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
| Example calls | Yes | Generated from `calls` in `graph.yaml`, plus links to worked examples |
| Related skills | Yes | Last section, generated from `edges` in `graph.yaml`; every link says when to follow it |

The router, [`game-tech-router`](../skills/game-tech-router/SKILL.md), and the reconstructed [`multiview-ai-texture-projection`](../skills/multiview-ai-texture-projection/SKILL.md) use their own section layouts, because they route and describe a procedure rather than integrate one library.
