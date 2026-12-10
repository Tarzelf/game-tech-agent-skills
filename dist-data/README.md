# dist-data: generated routing data

`routing.json` is the skill graph as one JSON file, for tools and pages that show how the router works. It is generated from `graph.yaml`, the skills' frontmatter, `examples/`, `evals/routing.yaml` and `evals/results.json` by `python3 tools/generate.py`. Don't edit it by hand: CI fails if it drifts. (The folder isn't called `dist`, so it stays tracked.)

## Schema (`schema_version: 1`)

| Key | Type | Meaning |
| --- | --- | --- |
| `schema_version` | int | Bumped on breaking changes |
| `router` | object | `name`, `path`, `steps` (ordered `{id, title, ask, do}`, Step 0 is the built-in check), `builtin` (`{engine, skill, use_instead}` rows) |
| `router.statechart` | object | The routing statechart both the playground and agents follow. `start`, `max_decisions_to_outcome` (N = 4), `states[]` (`{id, label, kind}`; kind is `start`, `decision`, `branch`, `outcome` or `end`), `transitions[]` (`{from, to, when}`), `outcome_cards[]` (`{state, outcome, card}` for the three outcome cards Skill, EngineFeature and NoSkill) and `noskill_cases[]` (`{engine, artifact, closest_skill, closest_skill_engines[]}`: engine and artifact pairs where no skill fits that engine, with the closest skill and the engines that have it, for the NoSkill card), `next_handoffs[]` (`{from, to, artifacts[], when}`: every skill-to-skill `next` edge and the artifact(s) it hands over, declared as `artifact:` on the edge in graph.yaml), `artifact_stages` (`{nodes[], edges[], rule}`: nodes are artifact stages, an edge means a next edge hands over the `from` artifact and the receiving skill produces the `to` artifact) and `artifact_stage_cycles[]` (cycles found in that graph; must be empty). Rule for `next` edges: each one must declare its artifact, and the artifact-stage graph must be a DAG even though the skill-level `next` edges loop. Transitions include Engine → NoSkill (engine filter leaves zero skills) and Constraint → NoSkill (zero skills left after the constraint) |
| `lookup` | object | `pairs[]`: every (have, need) artifact pair with at least one chain: `{have, need, outcome, chains[][], alternatives, engine_builtin}` |
| `edge_types` | object | Edge type → meaning. `requires` = before, `next` = after, `alternative`, `conflicts`, `engine-builtin` |
| `engines`, `stages` | arrays | Engine ids, and the pipeline stages `{id, title}` in order |
| `artifacts` | object | Artifact id → `{description, produced_by[], consumed_by[]}`. These are the handoff contracts |
| `skills[]` | array | `name`, `path`, `stage`, `engines`, `trigger`, `description`, `not_for` (the sentence), `not_for_use` (each "use …" target), `inputs`, `outputs`, `edges[]` (`{type, target, when}`), `incoming[]` (`{type, source, when}`), `calls[]` (`{prompt, action}`), `examples[]` (paths) |
| `examples[]` | array | `{path, title, type: positive or negative, skills[]}`. `skills` lists the skills linked in the example's Chain section in order of first mention, so it can include an alternative or an optional step; read the file for the run order |
| `eval` | object | `cases[]` (`{id, prompt, expected_first, expected_chain, near_miss}`; `near_miss` is a skill name, `none`, or `null`), `results` (per ref: `commit`, `runs[]` with `run` (int), `score`, `total`, `near_miss_score`, `near_miss_total`, `misses[]` of `{id, got}`), `picks` (ref → run number as a string → case id → first pick, a skill name, `none`, or `null` when the reply had no pick), `prompt_set_sha256` (over each case's id, prompt, first, chain and near_miss), `cli`, `scoring`, `date`, `about` |

An edge's `target` is a skill name, or `engine:<id>` for `engine-builtin`. `expected_first` is `none` when the right answer is the engine built-in. A near miss is a case whose `near_miss` names another skill.
