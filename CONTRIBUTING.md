# Contributing

Thanks for helping keep these skills accurate. This repo is a hub of game-dev agent skills, so correctness against upstream matters more than volume.

## What to contribute

- **Fixes** when an upstream project changes (new release, renamed API, changed license). These are the most useful PRs.
- **New skills** for open-source game-dev tools. See the candidates in the [roadmap](README.md#roadmap).
- **Docs**: clearer wording, better handoff rules in [docs/skill-sets.md](docs/skill-sets.md).

Open an issue first for a new skill, so two people don't write the same one.

## Adding a skill

1. Create `skills/<kebab-case-name>/SKILL.md` using the [skill template](docs/SKILL_TEMPLATE.md). The folder name must equal the `name:` field.
2. Write the `description` so it starts with "Use when" and says when the agent should load the skill.
3. Check every version, flag, API name, license and number against upstream source, a release tag or the docs. Link the source. Mark what you could not confirm as **unverified**, and label reconstructed steps as reconstructed.
4. Run the install and sample yourself where you can, and say in the skill what you ran.
5. Add the skill to the catalog and project-type lists in [README.md](README.md), to its set in [docs/skill-sets.md](docs/skill-sets.md), and to the "Related skills" line of its neighbours. Update the skill count badge.
6. Keep the license rule: this repo's MIT license covers skill text only. Record the upstream license in the skill and the catalog.

## PR checklist

- [ ] Folder name equals `name:`, and `description` starts with "Use when"
- [ ] Follows the [skill template](docs/SKILL_TEMPLATE.md), ending with a "Related skills" section
- [ ] Versions and APIs checked against upstream, with sources linked; unverified claims marked
- [ ] Upstream license recorded; no upstream code, binaries or media copied in (short cited excerpts only)
- [ ] No secrets, API keys or personal details
- [ ] Every relative link resolves and external links return 200
- [ ] No unfinished placeholder markers (the lint below finds them)
- [ ] README catalog row, skill-set entry and badge count updated, and the row matches the skill's own facts table
- [ ] Mermaid diagram (if edited) renders

## Quick lint before you open a PR

```bash
# frontmatter: name matches folder, description starts with "Use when"
for d in skills/*/; do n=$(basename "$d"); grep -q "^name: $n$" "$d/SKILL.md" || echo "name mismatch: $n"; grep -q '^description: Use ' "$d/SKILL.md" || echo "description should start with 'Use when': $n"; done
# placeholders
grep -rnE 'TOD[O]|FIXM[E]' --include='*.md' . || true
# diagram
npx -p @mermaid-js/mermaid-cli mmdc -i diagram.mmd -o /tmp/diagram.svg   # after copying the mermaid block into diagram.mmd
```

## Style

Plain, direct sentences. Commands in fenced blocks that can be copied as they are. No hype, and no claims you did not check.

## License

By contributing you agree that your contribution to the skill text and docs is released under the [MIT License](LICENSE). Upstream projects keep their own licenses.
