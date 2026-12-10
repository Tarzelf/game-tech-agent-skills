"""Agent-facing outputs generated from graph.yaml: AGENTS.md, llms.txt and
dist-data/routing.json. Called by tools/generate.py. Standard library only."""
import hashlib
import json
import os
import re

import gtas

SCHEMA_VERSION = 1
ROUTING_JSON = os.path.join("dist-data", "routing.json")
EDGE_MEANING = {
    "requires": "run the target before this skill; its output is an input here (before)",
    "next": "run the target after this skill; an output here is an input there (after)",
    "alternative": "use the target instead of this skill in the stated case (symmetric)",
    "conflicts": "don't combine with the target in the stated case (symmetric)",
    "engine-builtin": "the named engine already covers this; target is engine:<name>",
}
ENGINE_NAME = {"godot": "Godot", "unity": "Unity", "unreal": "Unreal", "web": "Web",
               "custom-cpp": "Custom C++", "any": "Any"}
GEN = "Generated from graph.yaml by tools/generate.py. Edit graph.yaml, then run the script."


def skill_path(name):
    return f"skills/{name}/SKILL.md"


def description(name):
    return gtas.read_skill(name)[2].get("description", "")


def not_for(desc):
    m = re.search(r"Not for (.*)$", desc)
    sentence = ("Not for " + m.group(1)) if m else ""
    use = [u.strip() for u in re.findall(r"\(use ([^)]*)\)", sentence)]
    return sentence, use


def eval_cases():
    return gtas.load_yaml(os.path.join(gtas.ROOT, "evals", "routing.yaml"))["cases"]


def prompt_set_hash(cases):
    data = json.dumps([[c["id"], c["prompt"], c["first"], c.get("chain") or [], c.get("near_miss")] for c in cases])
    return hashlib.sha256(data.encode()).hexdigest()


def load_results():
    with open(os.path.join(gtas.ROOT, "evals", "results.json"), encoding="utf-8") as fh:
        return json.load(fh)


def artifact_index(graph):
    out = {a: {"description": d, "produced_by": [], "consumed_by": []} for a, d in graph["artifacts"].items()}
    for s in graph["skills"]:
        for a in s["outputs"]:
            out[a]["produced_by"].append(s["name"])
        for a in s["inputs"]:
            out[a]["consumed_by"].append(s["name"])
    return out


def builtins(graph):
    rows = []
    for s in graph["skills"]:
        for e in s["edges"] or []:
            if e["type"] == "engine-builtin":
                rows.append({"engine": e["target"].split(":", 1)[1], "skill": s["name"], "use_instead": e["when"]})
    return sorted(rows, key=lambda r: (r["engine"], r["skill"]))


def incoming(graph):
    inc = {s["name"]: [] for s in graph["skills"]}
    for s in graph["skills"]:
        for e in s["edges"] or []:
            if e["target"] in inc:
                inc[e["target"]].append({"type": e["type"], "source": s["name"], "when": e["when"]})
    return inc


def score_runs(cases, results, skill_names):
    near = {c["id"] for c in cases if c.get("near_miss") in skill_names}
    expected = {c["id"]: c["first"] for c in cases}
    out = {}
    for key, ref in results["refs"].items():
        runs = []
        for run in ref["runs"]:
            ok = {i for i, got in run["picks"].items() if got == expected.get(i)}
            runs.append({"run": run["run"], "score": len(ok), "total": len(cases),
                         "near_miss_score": len(ok & near), "near_miss_total": len(near),
                         "misses": [{"id": i, "got": run["picks"][i]} for i in sorted(run["picks"]) if i not in ok]})
        out[key] = {"commit": ref["commit"], "runs": runs}
    return out


def routing_json(graph, exs):
    names = [s["name"] for s in graph["skills"]]
    inc = incoming(graph)
    cases = eval_cases()
    results = load_results()
    by_skill_examples = {n: [f"examples/{f}" for f, _, _, chain in exs if n in chain] for n in names}
    skills = []
    for s in graph["skills"]:
        desc = description(s["name"])
        sentence, use = not_for(desc)
        skills.append({
            "name": s["name"], "path": skill_path(s["name"]), "stage": s["stage"], "engines": s["engines"],
            "trigger": s["trigger"], "description": desc, "not_for": sentence, "not_for_use": use,
            "inputs": s["inputs"], "outputs": s["outputs"],
            "edges": [{"type": e["type"], "target": e["target"], "when": e["when"]} for e in s["edges"] or []],
            "incoming": inc[s["name"]],
            "calls": [{"prompt": c["prompt"], "action": c["action"]} for c in s.get("calls") or []],
            "examples": by_skill_examples[s["name"]],
        })
    data = {
        "schema_version": SCHEMA_VERSION,
        "generated_by": "tools/generate.py from graph.yaml, skills/*/SKILL.md, examples/, evals/routing.yaml and evals/results.json",
        "router": {"name": gtas.ROUTER, "path": skill_path(gtas.ROUTER), "steps": graph["router_steps"],
                   "builtin": builtins(graph)},
        "edge_types": EDGE_MEANING,
        "engines": graph["engines"],
        "stages": graph["stages"],
        "artifacts": artifact_index(graph),
        "skills": skills,
        "examples": [{"path": f"examples/{f}", "title": t, "type": k, "skills": chain} for f, t, k, chain in exs],
        "eval": {
            "about": results["about"], "cli": results["cli"], "scoring": results["scoring"], "date": results["date"],
            "prompt_set_sha256": prompt_set_hash(cases),
            "cases": [{"id": c["id"], "prompt": c["prompt"], "expected_first": c["first"],
                       "expected_chain": c.get("chain") or [], "near_miss": c.get("near_miss")} for c in cases],
            "results": score_runs(cases, results, set(names)),
            "picks": {k: {str(r["run"]): r["picks"] for r in v["runs"]} for k, v in results["refs"].items()},
        },
    }
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def agents_md(graph, exs):
    names = [s["name"] for s in graph["skills"]]
    arts = artifact_index(graph)
    L = [f"<!-- {GEN} -->", "", "# AGENTS.md: using game-tech-agent-skills robustly", "",
         f"This repo is {len(names)} [Agent Skills](https://agentskills.io/specification) for game development, "
         f"plus a router. This file is the protocol for an agent that uses them. Machine-readable copy: "
         f"[`{ROUTING_JSON}`]({ROUTING_JSON}). Index: [`llms.txt`](llms.txt).", "",
         "## Protocol", "",
         f"1. **Load the router first:** [`{gtas.ROUTER}`]({skill_path(gtas.ROUTER)}). Don't pick a skill from memory.",
         "2. **Built-in check (Step 0).** If the engine already does the job (table below), use the engine feature and load no skill.",
         "3. **Match on trigger, then engine.** Pick the skill whose trigger matches the goal and whose engines include "
         "yours (`any` matches every engine). A skill whose `takes` is empty starts from nothing.",
         "4. **Check preconditions.** If an input artifact is missing, run the skill that produces it first "
         "(its `requires` edge or the artifact table). Load the full `SKILL.md` and follow its install and version notes.",
         "5. **Follow the chain.** After a skill, follow its `next` edge whose `when` matches. Hand off exactly the "
         "artifact named in the contract, in the format the next skill reads (for example, no Meshopt or Draco into Godot).",
         "6. **Not-for hit.** If the request matches a skill's `Not for` line, switch to the skill in its `(use …)`. "
         "If that says engine built-in, stop and use the engine.",
         "7. **No match.** Say no skill applies and answer from the engine's own docs. Don't force a skill.",
         "8. **Verify outputs** with the skill's verify step at every boundary (for glTF, `gltf-transform validate` "
         "after each tool that writes it).",
         "9. **On failure,** use the skill's pitfalls section first, then its `alternative` edge. Report what failed "
         "and what you tried.",
         "10. **Don't invent** flags, versions, APIs or URLs. Copy commands from the skill. Anything a skill marks "
         "unverified or reconstructed stays marked in your answer.",
         "11. **Cite the skill** by name and path for each step you take.", "",
         "## Router steps", ""]
    for i, st in enumerate(graph["router_steps"]):
        L.append(f"- **Step {i}, {st['title'].lower()}.** {st['ask']} {st['do']}.")
    L += ["", "## Built-in check (Step 0)", "", "| Engine | Skip this skill | Use instead |", "| --- | --- | --- |"]
    for b in builtins(graph):
        L.append(f"| {ENGINE_NAME[b['engine']]} | `{b['skill']}` | {b['use_instead']} |")
    L += ["", "## Skills", "", "| Skill | Trigger | Takes → gives | Not for → use |", "| --- | --- | --- | --- |"]
    for s in graph["skills"]:
        if s["name"] == gtas.ROUTER:
            continue
        sentence, use = not_for(description(s["name"]))
        io = (", ".join(f"`{a}`" for a in s["inputs"]) or "–") + " → " + (", ".join(f"`{a}`" for a in s["outputs"]) or "–")
        L.append(f"| [`{s['name']}`]({skill_path(s['name'])}) | {s['trigger']} | {io} | {'; '.join(use) or '–'} |")
    L += ["", "## Edges (when to go where)", ""]
    for s in graph["skills"]:
        if s["name"] == gtas.ROUTER:
            continue
        es = [e for e in s["edges"] or [] if e["type"] != "engine-builtin"]
        if es:
            L.append(f"- `{s['name']}`: " + "; ".join(f"{e['type']} → `{e['target']}` ({e['when']})" for e in es))
    L += ["", "## Artifact contracts", "", "| Artifact | Meaning | Produced by | Consumed by |", "| --- | --- | --- | --- |"]
    for a, info in arts.items():
        L.append(f"| `{a}` | {info['description']} | {', '.join(info['produced_by']) or '–'} | {', '.join(info['consumed_by']) or '–'} |")
    L += ["", "## Worked examples", "", "Each goes from the user's sentence to the first action to the finished output.", ""]
    for f, t, k, chain in exs:
        tail = ("skills " + ", ".join(f"`{c}`" for c in chain) + " (order and alternatives in the file)") if chain else "no skill: engine built-in (negative example)"
        L.append(f"- [{t}](examples/{f}): {tail}")
    L += ["", "## Edge types", ""]
    for t, m in EDGE_MEANING.items():
        L.append(f"- `{t}`: {m}")
    return "\n".join(L) + "\n"


def llms_txt(graph, exs):
    n = len(graph["skills"])
    L = ["# Game Tech Agent Skills", "",
         f"> {n} connected Agent Skills (SKILL.md folders) that help coding agents ship games: meshes, glTF, UVs, "
         "textures, engine import, physics, navigation, terrain, animation, VFX, music and rendering. A router skill "
         "picks the right one and checks for engine built-ins first.", "",
         f"Load `{gtas.ROUTER}` first, then follow the protocol in AGENTS.md. Relations between skills live in "
         "graph.yaml; every list below is generated from it.", "",
         "## Start here", "",
         f"- [{gtas.ROUTER}]({skill_path(gtas.ROUTER)}): the router. Built-in check, then goal, engine and constraint",
         "- [AGENTS.md](AGENTS.md): the robust-usage protocol, skill table, edges and artifact contracts",
         f"- [Routing data]({ROUTING_JSON}): the same graph as JSON, plus the routing eval prompts and results",
         "", "## Skills", ""]
    for s in graph["skills"]:
        if s["name"] != gtas.ROUTER:
            L.append(f"- [{s['name']}]({skill_path(s['name'])}): {s['trigger']}")
    L += ["", "## Examples", ""]
    for f, t, k, chain in exs:
        L.append(f"- [{t}](examples/{f}): " + (("skills " + ", ".join(chain)) if chain else "no skill, engine built-in"))
    L += ["", "## Optional", "",
          "- [README](README.md): install and overview",
          "- [graph.yaml](graph.yaml): source of truth for skills, artifacts and edges",
          f"- [Routing eval prompts](evals/routing.yaml): {len(eval_cases())} labelled prompts",
          "- [Routing data schema](dist-data/README.md): fields in routing.json",
          "- [Contributing](CONTRIBUTING.md): how to add a skill"]
    return "\n".join(L) + "\n"


def render(graph, exs):
    root = gtas.ROOT
    return {
        os.path.join(root, "AGENTS.md"): agents_md(graph, exs),
        os.path.join(root, "llms.txt"): llms_txt(graph, exs),
        os.path.join(root, ROUTING_JSON): routing_json(graph, exs),
    }
