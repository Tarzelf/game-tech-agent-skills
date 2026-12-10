# Contributing

Thanks for helping keep these skills accurate. This repo is a hub of game-dev agent skills, so correctness against upstream matters more than volume.

## What to contribute

- **Fixes** when an upstream project changes (new release, renamed API, changed license). These are the most useful PRs.
- **New skills** for open-source game-dev tools. See the candidates in the [roadmap](README.md#roadmap).
- **Docs**: clearer wording, better handoff rules in [docs/skill-sets.md](docs/skill-sets.md).

Open an issue first for a new skill, so two people don't write the same one.

## Adding a skill

1. Create `skills/<kebab-case-name>/SKILL.md` from the [skill template](docs/SKILL_TEMPLATE.md). The folder name must equal the `name:` field.
2. Write the `description` for routing, because agents pick a skill from it alone:
   - open with the trigger ("Use when …");
   - name the real file types, engines and error messages an agent will see;
   - end with a "Not for X (use Y)" clause naming the nearest sibling skill or "the engine built-in";
   - keep it a plain YAML value: no `: ` or ` #`, and **300 characters at most** (CI fails above that), with one "Not for X (use Y)" line.
3. Check every version, flag, API name, license and number against upstream source, a release tag or the docs. Link the source. Mark what you could not confirm as **unverified**, and label reconstructed steps as reconstructed.
4. Add the skill to [`graph.yaml`](graph.yaml): its stage, engines, `inputs` and `outputs` artifacts, a short `trigger`, two `calls` (prompt → action), and typed `edges`, each with a `when` of 120 characters or fewer:
   - `next` / `requires`: an artifact one skill outputs must be an input of the other;
   - `alternative` / `conflicts`: add the edge on both skills;
   - `engine-builtin`: target `engine:godot`, `engine:unity` or `engine:unreal` when the engine already covers it.
   Also add a `next` edge from `game-tech-router`.
5. Use the skill in at least one [example](examples/README.md). Copy commands from the skill: CI checks that every code line in an example appears in a `SKILL.md`.
6. If the skill has a near-miss sibling, add a case to [`evals/routing.yaml`](evals/routing.yaml).
7. Run the generator and the validator, and commit what the generator wrote:

   ```bash
   python3 tools/generate.py
   python3 tools/validate.py
   ```

8. Keep the license rule: this repo's MIT license covers skill text only. Record the upstream license in the skill.

## PR checklist

- [ ] `python3 tools/validate.py` passes (it also runs the generator check)
- [ ] Description opens with the trigger and has a "Not for X (use Y)" clause
- [ ] Versions and APIs checked against upstream, with sources linked; unverified claims marked
- [ ] Upstream license recorded; no upstream code, binaries or media copied in (short cited excerpts only)
- [ ] No secrets, API keys, private paths or personal details; example calls use placeholders such as `<YOUR_API_KEY>`
- [ ] External links return 200
- [ ] If you changed relations: `graph.yaml` edited, not the generated blocks

## Routing eval (by hand, before a release)

```bash
python3 tools/eval_routing.py --ref origin/main --cmd "claude -p" --out /tmp/baseline.json
python3 tools/eval_routing.py --ref HEAD --cmd "claude -p" --out /tmp/candidate.json
```

When you change `evals/routing.yaml`, re-run three times per ref and record the first picks in `evals/results.json`: the validator checks that file's `prompt_set_sha256` against the prompts, and `dist-data/routing.json` is generated from it.

Any CLI that reads a prompt on stdin and prints a reply works as `--cmd`. The script runs it in an empty temporary folder so the model can't read the expected answers. Report both scores in the PR.

## Style

Plain, direct sentences. Commands in fenced blocks that can be copied as they are. No hype, and no claims you did not check.

## License

By contributing you agree that your contribution to the skill text and docs is released under the [MIT License](LICENSE). Upstream projects keep their own licenses.
