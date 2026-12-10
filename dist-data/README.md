# dist-data: generated routing data

`routing.json` is the skill graph as one JSON file, for tools and pages that show how the router works. It is generated from `graph.yaml`, the skills' frontmatter, `examples/`, `evals/routing.yaml` and `evals/results.json` by `python3 tools/generate.py`. Don't edit it by hand: CI fails if it drifts. (The folder isn't called `dist`, so it stays tracked.)

## Schema (`schema_version: 1`)

| Key | Type | Meaning |
| --- | --- | --- |
| `schema_version` | int | Bumped on breaking changes |
| `router` | object | `name`, `path`, `steps` (ordered `{id, title, ask, do}`, Step 0 is the built-in check), `builtin` (`{engine, skill, use_instead}` rows) |
| `edge_types` | object | Edge type → meaning. `requires` = before, `next` = after, `alternative`, `conflicts`, `engine-builtin` |
| `engines`, `stages` | arrays | Engine ids, and the pipeline stages `{id, title}` in order |
| `artifacts` | object | Artifact id → `{description, produced_by[], consumed_by[]}`. These are the handoff contracts |
| `skills[]` | array | `name`, `path`, `stage`, `engines`, `trigger`, `description`, `not_for` (the sentence), `not_for_use` (each "use …" target), `inputs`, `outputs`, `edges[]` (`{type, target, when}`), `incoming[]` (`{type, source, when}`), `calls[]` (`{prompt, action}`), `examples[]` (paths) |
| `examples[]` | array | `{path, title, type: positive or negative, chain[]}` |
| `eval` | object | `cases[]` (`{id, prompt, expected_first, expected_chain, near_miss}`), `results` (per ref: `commit`, `runs[]` with `score`, `total`, `near_miss_score`, `near_miss_total`, `misses[]`), `picks` (ref → run → case id → first pick), `prompt_set_sha256`, `cli`, `scoring`, `date`, `about` |

An edge's `target` is a skill name, or `engine:<id>` for `engine-builtin`. `expected_first` is `none` when the right answer is the engine built-in. A near miss is a case whose `near_miss` names another skill.
