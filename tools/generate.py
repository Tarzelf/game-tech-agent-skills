#!/usr/bin/env python3
"""Write every generated block from graph.yaml.

  python3 tools/generate.py          rewrite generated blocks in place
  python3 tools/generate.py --check  exit 1 if any file would change (used in CI)

Generated blocks sit between <!-- BEGIN GENERATED: <id> --> and
<!-- END GENERATED: <id> --> markers. Edit graph.yaml, not the blocks.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gtas
import export  # noqa: E402

NOTE = "<!-- Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script. -->"
LABEL = {
    "requires": "Requires",
    "next": "Next",
    "alternative": "Instead",
    "conflicts": "Conflicts",
}
ENGINE_NAME = {"godot": "Godot", "unity": "Unity", "unreal": "Unreal", "web": "Web",
               "custom-cpp": "Custom C++", "any": "Any"}


REPO_URL = "https://github.com/Tarzelf/game-tech-agent-skills"


def repo_link(graph, rel):
    """Absolute GitHub link to a repo path, pinned to graph.yaml's release_tag.

    Installed skill folders sit side by side without the rest of the repo, so links
    from a skill to files outside skills/ must be absolute to keep working.
    """
    kind = "tree" if os.path.isdir(os.path.join(gtas.ROOT, rel)) else "blob"
    return f"{REPO_URL}/{kind}/{graph['release_tag']}/{rel.rstrip('/')}"


def index(graph):
    return {s["name"]: s for s in graph["skills"]}


def examples():
    """Return [(filename, title, type, [skills in Chain])] from examples/*.md."""
    out = []
    folder = os.path.join(gtas.ROOT, "examples")
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md") or name == "README.md":
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            text = fh.read()
        title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
        kind = "negative" if re.search(r"^Type: negative\s*$", text, re.M) else "positive"
        chain = re.search(r"^## Chain\n(.*?)(?=^## )", text, re.M | re.S)
        skills = re.findall(r"\]\(\.\./skills/([a-z0-9-]+)/SKILL\.md\)", chain.group(1)) if chain else []
        out.append((name, title, kind, skills))
    return out


def link(name, prefix="../"):
    return f"[{name}]({prefix}{name}/SKILL.md)"


def artifacts_line(graph, skill):
    arts = graph["artifacts"]
    def fmt(items, empty):
        return "\n".join(f"- `{a}`: {arts[a]}" for a in items) if items else f"- {empty}"
    return ("**Takes:**\n\n" + fmt(skill["inputs"], "nothing upstream; start here") +
            "\n\n**Produces:**\n\n" + fmt(skill["outputs"], "a skill choice"))


def related_block(graph, skill):
    if skill["name"] == gtas.ROUTER:
        return "\n".join([NOTE, "", "Every skill in this pack is one hop from here: see [Pick a skill](#pick-a-skill) above, "
                          f"the [skill sets index]({repo_link(graph, 'docs/skill-sets.md')}) and "
                          f"the [worked examples]({repo_link(graph, 'examples/README.md')})."])
    lines = [NOTE, "", artifacts_line(graph, skill), "", "**Where to go next, and when:**", ""]
    required = {e["target"] for e in skill["edges"] or [] if e["type"] == "requires"}
    incoming = []
    for other in graph["skills"]:
        if other["name"] in (skill["name"], gtas.ROUTER):
            continue
        for e in other["edges"] or []:
            if e["target"] == skill["name"] and e["type"] == "next" and other["name"] not in required:
                incoming.append((other["name"], e["when"]))
    order = ["requires", "next", "alternative", "conflicts", "engine-builtin"]
    edges = sorted(skill["edges"] or [], key=lambda e: order.index(e["type"]))
    for src, when in incoming:
        lines.append(f"- **Comes from** {link(src)}: {when}.")
    for e in edges:
        if e["type"] == "engine-builtin":
            eng = ENGINE_NAME[e["target"].split(":", 1)[1]]
            lines.append(f"- **Built into {eng}:** {e['when']}.")
        else:
            lines.append(f"- **{LABEL[e['type']]}** {link(e['target'])}: {e['when']}.")
    if skill["name"] != gtas.ROUTER:
        lines.append(f"- **Routed from** {link(gtas.ROUTER)}: load it first when you are unsure which skill applies.")
    return "\n".join(lines)


def calls_block(graph, skill, exs):
    lines = [NOTE, ""]
    for c in skill.get("calls") or []:
        lines.append(f"- \"{c['prompt']}\" → {c['action']}.")
    mine = [(f, t) for f, t, _, chain in exs if skill["name"] in chain or skill["name"] == gtas.ROUTER]
    if mine:
        lines.append("")
        lines.append("Worked examples: " + " · ".join(f"[{t}]({repo_link(graph, 'examples/' + f)})" for f, t in mine))
    return "\n".join(lines)


def router_table(graph):
    rows = ["| You need… | Engines | Load | Takes → produces |", "| --- | --- | --- | --- |"]
    router = index(graph)[gtas.ROUTER]
    by_name = index(graph)
    for e in router["edges"]:
        s = by_name[e["target"]]
        engines = ", ".join(ENGINE_NAME[x] for x in s["engines"])
        io = (", ".join(f"`{a}`" for a in s["inputs"]) or "–") + " → " + (", ".join(f"`{a}`" for a in s["outputs"]) or "–")
        rows.append(f"| {e['when'][0].upper() + e['when'][1:]} | {engines} | {link(s['name'])} | {io} |")
    return "\n".join([NOTE, ""] + rows)


def readme_router(graph):
    """Short 'I want to X -> start with Y' table for the README first screen."""
    by_name = index(graph)
    rows = ["| I want to… | Start with |", "| --- | --- |"]
    for e in by_name[gtas.ROUTER]["edges"]:
        rows.append(f"| {e['when'][0].upper() + e['when'][1:]} | {link(e['target'], 'skills/')} |")
    return "\n".join([NOTE, ""] + rows)


def builtin_table(graph):
    rows = ["| Engine | Before you load… | Use this instead |", "| --- | --- | --- |"]
    items = []
    for s in graph["skills"]:
        for e in s["edges"] or []:
            if e["type"] == "engine-builtin":
                items.append((ENGINE_NAME[e["target"].split(":", 1)[1]], s["name"], e["when"]))
    for eng, name, when in sorted(items):
        rows.append(f"| {eng} | {link(name)} | {when} |")
    return "\n".join([NOTE, ""] + rows)


def artifact_table(graph):
    rows = ["| I have… | Load | To get… |", "| --- | --- | --- |"]
    arts = graph["artifacts"]
    for a, desc in arts.items():
        for s in graph["skills"]:
            ops = s.get("operations") or []
            if ops:
                for op in ops:
                    if a in (op.get("inputs") or []):
                        outs = ", ".join(f"`{o}`" for o in op.get("outputs") or [])
                        rows.append(f"| `{a}` ({desc}) | {link(s['name'])} ({op['id']}) | {outs} |")
            elif a in s["inputs"]:
                outs = ", ".join(f"`{o}`" for o in s["outputs"])
                rows.append(f"| `{a}` ({desc}) | {link(s['name'])} | {outs} |")
    return "\n".join([NOTE, ""] + rows)


def mermaid(graph):
    ids = {s["name"]: f"n{i}" for i, s in enumerate(graph["skills"])}
    out = ["```mermaid", "flowchart LR"]
    for st in graph["stages"]:
        members = [s for s in graph["skills"] if s["stage"] == st["id"] and s["name"] != gtas.ROUTER]
        if not members:
            continue
        out.append(f'  subgraph {st["id"].replace("-", "_")}["{st["title"]}"]')
        for s in members:
            out.append(f'    {ids[s["name"]]}["{s["name"]}"]')
        out.append("  end")
    seen = set()
    for s in graph["skills"]:
        if s["name"] == gtas.ROUTER:
            continue
        for e in s["edges"] or []:
            t = e["target"]
            if e["type"] == "next":
                out.append(f"  {ids[s['name']]} --> {ids[t]}")
            elif e["type"] == "requires":
                key = (t, s["name"], "next")
                if not any(x["type"] == "next" and x["target"] == s["name"] for x in index(graph)[t]["edges"] or []):
                    out.append(f"  {ids[t]} --> {ids[s['name']]}")
                seen.add(key)
            elif e["type"] in ("alternative", "conflicts"):
                pair = tuple(sorted((s["name"], t))) + (e["type"],)
                if pair in seen:
                    continue
                seen.add(pair)
                label = "instead" if e["type"] == "alternative" else "conflicts"
                out.append(f"  {ids[s['name']]} -. {label} .- {ids[t]}")
    out.append("```")
    return "\n".join(out)


def readme_table(graph):
    rows = ["| Skill | Load it when | Takes | Produces |", "| --- | --- | --- | --- |"]
    for st in graph["stages"]:
        for s in graph["skills"]:
            if s["stage"] != st["id"]:
                continue
            ins = ", ".join(f"`{a}`" for a in s["inputs"]) or "–"
            outs = ", ".join(f"`{a}`" for a in s["outputs"]) or "–"
            rows.append(f"| [{s['name']}](skills/{s['name']}/SKILL.md) | {s['trigger']} | {ins} | {outs} |")
    return "\n".join([NOTE, ""] + rows)


def readme_examples(exs):
    rows = [NOTE, ""]
    for f, t, kind, chain in exs:
        chain_txt = " → ".join(f"`{c}`" for c in chain) if chain else "no skill (engine built-in)"
        rows.append(f"- [{t}](examples/{f}): {chain_txt}")
    return "\n".join(rows)


WHY = {
    "game-tech-router": "Picks the right skill and checks engine built-ins first, so agents don't load the wrong tool",
    "multiview-ai-texture-projection": "Gives raw AI meshes a unique painted texture without hand painting",
    "xatlas-uv-unwrap": "Textures, baking and painting all need clean UVs, and AI meshes rarely have them",
    "material-maker": "Makes tileable PBR materials offline, so levels get consistent surfaces fast",
    "splat-real-human": "Turns one photo into a realistic person splat for experiments and reference",
    "meshoptimizer": "Smaller, GPU-friendly meshes and LODs keep frame rates and downloads in check",
    "gltf-transform-pipeline": "Scripted glTF cleanup, compression and validation catch broken assets before import",
    "godot-asset-import": "Gets GLB files into Godot 4 correctly, including headless CI and runtime loads",
    "unity-gltfast-import": "Gets GLB files into Unity 6 in the editor or at runtime from a URL or file",
    "jolt-physics": "Fast rigid bodies, characters and vehicles for custom engines and servers",
    "recast-navigation": "Navmeshes, pathfinding and crowds so characters move through a level",
    "fastnoise2": "Fast noise in bulk for heightmaps, volumes and masks that build worlds",
    "terrain3d": "Large sculptable, paintable terrain for Godot open worlds",
    "godot-voxel-tools": "Terrain players can dig, build and destroy",
    "ozz-animation": "Efficient skeletal animation sampling and blending for custom engines",
    "effekseer": "Artists author particle effects once and play them across engines",
    "walzer-adaptive-music": "Small code-defined music that follows gameplay intensity",
    "the-forge": "A cross-platform renderer base for teams writing their own engine",
    "gaussian-splat-rendering": "Shows Gaussian splats next to regular meshes in three.js on the web",
}


def whats_inside(graph):
    """Skills grouped by stage, one line each on why the skill matters."""
    missing = [s["name"] for s in graph["skills"] if s["name"] not in WHY]
    if missing:
        raise SystemExit("tools/generate.py WHY is missing: " + ", ".join(missing))
    out = [NOTE]
    for st in graph["stages"]:
        members = [s for s in graph["skills"] if s["stage"] == st["id"]]
        if not members:
            continue
        out += ["", f"### {st['title']}", "", "| Skill | Why it matters |", "| --- | --- |"]
        for s in members:
            out.append(f"| [{s['name']}](skills/{s['name']}/SKILL.md) | {WHY[s['name']]} |")
    return "\n".join(out)


def recent_changes(limit=5):
    """The newest merged pull requests listed in CHANGELOG.md."""
    path = os.path.join(gtas.ROOT, "CHANGELOG.md")
    with open(path, encoding="utf-8") as fh:
        rows = re.findall(r"^- (.+ \(\[#(\d+)\]\([^)]+\)\))$", fh.read(), re.M)
    rows.sort(key=lambda r: int(r[1]), reverse=True)
    return "\n".join([NOTE.replace("graph.yaml", "CHANGELOG.md")] + [""] + [f"- {r[0]}" for r in rows[:limit]])


def replace_block(text, block_id, body, path):
    pat = re.compile(
        rf"(<!-- BEGIN GENERATED: {re.escape(block_id)} -->\n).*?(<!-- END GENERATED: {re.escape(block_id)} -->)",
        re.S)
    if not pat.search(text):
        raise SystemExit(f"{path}: missing generated block '{block_id}'")
    return pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text)


def router_protocol(graph):
    """The compressed usage protocol inside the router, from the same graph.yaml list as AGENTS.md."""
    return (NOTE + "\n\n## Usage protocol\n\n"
            "Follow these steps in order. This is the protocol from `AGENTS.md`, compressed so it "
            "travels with the installed router.\n\n" + "\n".join(export.protocol_lines(graph, "short")))


def skill_tail(graph, skill, exs):
    return ("## Example calls\n\n"
            "<!-- BEGIN GENERATED: calls -->\n" + calls_block(graph, skill, exs) + "\n<!-- END GENERATED: calls -->\n\n"
            "## Related skills\n\n"
            "<!-- BEGIN GENERATED: related -->\n" + related_block(graph, skill) + "\n<!-- END GENERATED: related -->\n")


def render_all():
    graph = gtas.load_graph()
    exs = examples()
    outputs = {}
    for skill in graph["skills"]:
        path, text, _ = gtas.read_skill(skill["name"])
        cut = re.search(r"^## Example calls\n|^## Related skills\n", text, re.M)
        if not cut:
            raise SystemExit(f"{path}: needs a '## Related skills' section to replace")
        extra = [h for h in re.findall(r"^## .+$", text[cut.start():], re.M)
                 if h not in ("## Example calls", "## Related skills")]
        if extra:
            raise SystemExit(f"{path}: move {extra[0]!r} above '## Example calls'; "
                             "everything from there down is generated")
        head = text[: cut.start()].rstrip("\n") + "\n\n"
        new = head + skill_tail(graph, skill, exs)
        if skill["name"] == gtas.ROUTER:
            new = replace_block(new, "router-table", router_table(graph), path)
            new = replace_block(new, "builtin", builtin_table(graph), path)
            new = replace_block(new, "artifacts", artifact_table(graph), path)
            new = replace_block(new, "protocol", router_protocol(graph), path)
        outputs[path] = new
    readme = os.path.join(gtas.ROOT, "README.md")
    with open(readme, encoding="utf-8") as fh:
        text = fh.read()
    text = replace_block(text, "router", readme_router(graph), readme)
    text = replace_block(text, "graph", NOTE + "\n\n" + mermaid(graph), readme)
    text = replace_block(text, "skill-table", readme_table(graph), readme)
    text = replace_block(text, "examples", readme_examples(exs), readme)
    text = replace_block(text, "whats-inside", whats_inside(graph), readme)
    text = replace_block(text, "recent-changes", recent_changes(), readme)
    outputs[readme] = text
    outputs.update(export.render(graph, exs))
    return outputs


def main():
    check = "--check" in sys.argv
    changed = []
    for path, new in render_all().items():
        old = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                old = fh.read()
        if old != new:
            changed.append(os.path.relpath(path, gtas.ROOT))
            if not check:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new)
    if check and changed:
        print("Generated files are out of date. Run: python3 tools/generate.py")
        for c in changed:
            print("  drift:", c)
        return 1
    if changed:
        print(f"updated {len(changed)} file(s): " + ", ".join(changed))
    else:
        print("generated blocks are up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
