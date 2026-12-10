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
    data = json.dumps([[c["id"], c["prompt"], c["first"], c.get("chain") or [], c.get("near_miss"),
                        c.get("subset", "routing"), c.get("none_outcome")] for c in cases])
    return hashlib.sha256(data.encode()).hexdigest()


def load_results():
    with open(os.path.join(gtas.ROOT, "evals", "results.json"), encoding="utf-8") as fh:
        return json.load(fh)


def artifact_index(graph):
    out = {a: {"description": d, "produced_by": [], "consumed_by": []} for a, d in graph["artifacts"].items()}
    for s in graph["skills"]:
        ops = s.get("operations") or []
        for a in list(s["outputs"]) + [o for op in ops for o in op.get("outputs") or []]:
            if a in out and s["name"] not in out[a]["produced_by"]:
                out[a]["produced_by"].append(s["name"])
        for a in list(s["inputs"]) + [i for op in ops for i in op.get("inputs") or []]:
            if a in out and s["name"] not in out[a]["consumed_by"]:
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
    err = {c["id"] for c in cases if c.get("subset") == "error-start"}
    routing = {c["id"] for c in cases} - err
    orig = {c["id"] for c in cases if int(c["id"][1:]) <= 48}
    near_orig = near & orig
    expected = {c["id"]: c["first"] for c in cases}

    def part(ok, ids):
        return {"score": len(ok & ids), "total": len(ids)}
    out = {}
    for key, ref in results["refs"].items():
        runs = []
        for run in ref["runs"]:
            ok = {i for i, got in run["picks"].items() if got == expected.get(i)}
            runs.append({"run": run["run"], "score": len(ok), "total": len(cases),
                         "near_miss_score": len(ok & near), "near_miss_total": len(near),
                         "routing": part(ok, routing),
                         "original_48": part(ok, orig), "original_48_near_miss": part(ok, near_orig),
                         "error_start": part(ok, err),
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
            **({"operations": [{**{k: v for k, v in op.items() if k != "terminal"},
                                "terminal": _truthy(op.get("terminal"))} for op in s["operations"]]}
               if s.get("operations") else {}),
            **({"fallback": s["fallback"]} if s.get("fallback") else {}),
            "edges": [{"type": e["type"], "target": e["target"], "when": e["when"],
                       **({"artifact": e["artifact"]} if e.get("artifact") else {}),
                       **({"operation": e["operation"]} if e.get("operation") else {})} for e in s["edges"] or []],
            "incoming": inc[s["name"]],
            "calls": [{"prompt": c["prompt"], "action": c["action"]} for c in s.get("calls") or []],
            "examples": by_skill_examples[s["name"]],
        })
    data = {
        "schema_version": SCHEMA_VERSION,
        "generated_by": "tools/generate.py from graph.yaml, skills/*/SKILL.md, examples/, evals/routing.yaml and evals/results.json",
        "router": {"name": gtas.ROUTER, "path": skill_path(gtas.ROUTER), "steps": graph["router_steps"],
                   "builtin": builtins(graph), "statechart": statechart(graph)},
        "edge_types": EDGE_MEANING,
        "engines": graph["engines"],
        "stages": graph["stages"],
        "artifacts": artifact_index(graph),
        "skills": skills,
        "lookup": {"about": "Precomputed artifact chains from the next edges. The page's Have X / Need Y lookup reads this.",
                   "pairs": lookup_table(graph)},
        "near_miss_pairs": graph["near_miss_pairs"],
        "stop_rules": graph["stop_rules"],
        "examples": [{"path": f"examples/{f}", "title": t, "type": k, "skills": chain} for f, t, k, chain in exs],
        "eval": {
            "about": results["about"], "cli": results["cli"], "scoring": results["scoring"], "date": results["date"],
            "prompt_set_sha256": prompt_set_hash(cases),
            "cases": [{"id": c["id"], "prompt": c["prompt"], "expected_first": c["first"],
                       "expected_chain": c.get("chain") or [], "near_miss": c.get("near_miss"),
                       "subset": c.get("subset", "routing"), "outcome": outcome_of(c)} for c in cases],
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
         f"[`{ROUTING_JSON}`]({ROUTING_JSON}). Index: [`llms.txt`](llms.txt). Long form with failure recovery, stop rules and self-checks: "
         "[docs/agent-guide.md](docs/agent-guide.md). Routing decisions: [docs/routing.md](docs/routing.md).", "",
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
         "12. **Don't loop on the same artifact.** Every skill-to-skill `next` edge names the artifact it hands over "
         "(`artifact:` in `graph.yaml`; `router.statechart.next_handoffs` in the export). Follow `next` edges only while "
         "the artifact moves forward: raw mesh → clean mesh → unwrapped mesh → textured mesh → packed or optimized GLB → "
         "validated GLB. `gltf-transform-pipeline` is split by operation: clean (mesh.raw → mesh.clean), pack (mesh.textured "
         "or splat → glb.packed) and validate (glb.optimized or glb.packed → glb.validated, terminal: validation inspects the file and "
         "never sends it back to cleanup). If the next skill would hand back an artifact from a stage you already passed, "
         "stop and report instead of chaining again. The router's own `next` edges to skills are exempt: they carry the "
         "request, not an artifact.",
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
         "- [Agent guide](docs/agent-guide.md): pre-flight, chaining, failure recovery per skill, stop rules, self-checks",
         "- [Routing](docs/routing.md): the decision statechart, order of checks, ties, hops and near-miss pairs",
         f"- [Routing data]({ROUTING_JSON}): the same graph as JSON, plus the routing eval prompts and results",
         "- [Skills data](dist-data/skills.json): per-skill triggers, not-for, edges, calls and recovery rows for the page",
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
        os.path.join(root, "dist-data", "skills.json"): skills_json(graph),
        os.path.join(root, "docs", "routing.md"): routing_md(graph),
        os.path.join(root, "docs", "agent-guide.md"): agent_guide_md(graph, exs),
    }


# ---------------------------------------------------------------- routing statechart (AC-GT30)

OUTCOME_CARDS = {
    "skill": "Load this skill: {skill}",
    "engine-feature": "Your engine already does this: load no skill",
    "no-skill": "No skill in this pack fits. Closest skill: {closest_skill} (engines: {closest_skill_engines})",
}


def index_skills(graph):
    return {s["name"]: s for s in graph["skills"]}


def noskill_cases(graph):
    """Pairs (engine, artifact) where no skill for that engine produces or consumes the artifact,
    but some skill for another engine does. GT31: the NoSkill card names the closest skill and its engines."""
    engines = [e for e in graph["engines"] if e != "any"]
    rows = []
    by = index_skills(graph)
    for eng in engines:
        for art in graph["artifacts"]:
            touching = [s["name"] for s in graph["skills"] if s["name"] != gtas.ROUTER
                        and (art in s["inputs"] or art in s["outputs"])]
            if not touching:
                continue
            fits = [n for n in touching if eng in by[n]["engines"] or "any" in by[n]["engines"]]
            if fits:
                continue
            closest = sorted(touching)[0]
            rows.append({"engine": eng, "artifact": art, "closest_skill": closest,
                         "closest_skill_engines": [e for e in by[closest]["engines"]]})
    return rows


def statechart(graph):
    sc = dict(graph["statechart"])
    cards = []
    for s in sc["states"]:
        if s["kind"] == "outcome":
            cards.append({"state": s["id"], "outcome": s["outcome"], "card": OUTCOME_CARDS[s["outcome"]]})
    sc["outcome_cards"] = cards
    sc["noskill_cases"] = noskill_cases(graph)
    sc["next_handoffs"] = next_handoffs(graph)
    sc["artifact_stages"] = stage_export(graph)
    sc["artifact_stage_cycles"] = [" -> ".join(c) for c in stage_cycles(graph)]
    return sc


def state_ids(graph):
    return {s["id"]: "S_" + s["id"].replace("-", "_") for s in statechart(graph)["states"]}


def statechart_mermaid(graph):
    sc = statechart(graph)
    ids = state_ids(graph)
    label = {s["id"]: s["label"].replace('"', "'") for s in sc["states"]}
    out = ["```mermaid", "stateDiagram-v2", f"  [*] --> {ids[sc['start']]}"]
    for s in sc["states"]:
        out.append(f'  state "{label[s["id"]]}" as {ids[s["id"]]}')
    for tr in sc["transitions"]:
        when = tr["when"].replace(":", " -")
        out.append(f"  {ids[tr['from']]} --> {ids[tr['to']]}: {when}")
    out.append("```")
    return "\n".join(out)


def statechart_check(graph):
    """Structural check of the statechart. Returns a list of problems."""
    sc = statechart(graph)
    kind = {s["id"]: s["kind"] for s in sc["states"]}
    adj = collections_defaultdict(list)
    for t in sc["transitions"]:
        adj[t["from"]].append(t["to"])
    problems = []
    n_limit = sc["max_decisions_to_outcome"]
    outcomes = {s for s, k in kind.items() if k == "outcome"}

    # 1. cycles among states, ignoring the documented Next -> Skill return (a chain, not a decision)
    def cycles(skip):
        seen, stack, found = set(), [], []
        def dfs(u):
            stack.append(u)
            for v in adj[u]:
                if (u, v) in skip:
                    continue
                if v in stack:
                    found.append(stack[stack.index(v):] + [v])
                elif v not in seen:
                    dfs(v)
            stack.pop()
            seen.add(u)
        for s in kind:
            if s not in seen:
                dfs(s)
        return found
    for c in cycles({("next", "skill")}):
        problems.append("cycle in the statechart: " + " -> ".join(c))

    # 2. reachability and decisions to the first outcome
    def walk(u, decisions, path):
        k = kind[u]
        d = decisions + (1 if k == "decision" else 0)
        if k == "outcome":
            return [(u, d, path + [u])]
        res = []
        for v in adj[u]:
            if v in path:
                continue
            res += walk(v, d, path + [u])
        return res
    reached = walk(sc["start"], 0, [])
    for o, d, path in reached:
        if d > n_limit:
            problems.append(f"{o} is {d} decisions from start (limit {n_limit}): {' -> '.join(path)}")
    got = {o for o, _, _ in reached}
    for o in sorted(outcomes - got):
        problems.append(f"outcome {o} is unreachable from start")
    reachable = set()
    frontier = [sc["start"]]
    while frontier:
        u = frontier.pop()
        if u in reachable:
            continue
        reachable.add(u)
        frontier += adj[u]
    for s in sorted(set(kind) - reachable):
        problems.append(f"state {s} is unreachable from start")
    # 3. every non-outcome state must be able to reach an outcome or end
    ends = {s for s, k in kind.items() if k in ("outcome", "end")}
    for s in kind:
        if s in ends:
            continue
        seen, fr, ok = set(), [s], False
        while fr:
            u = fr.pop()
            if u in seen:
                continue
            seen.add(u)
            if u in ends and u != s:
                ok = True
            fr += adj[u]
        if not ok:
            problems.append(f"state {s} is a dead end: it reaches no outcome")
    return problems


def collections_defaultdict(factory):
    import collections
    return collections.defaultdict(factory)


def next_cycle_skills(graph):
    """Cycle among skills through next edges only, if any."""
    adj = collections_defaultdict(list)
    for s in graph["skills"]:
        if s["name"] == gtas.ROUTER:
            continue
        for e in s["edges"] or []:
            if e["type"] == "next" and e["target"] != gtas.ROUTER:
                adj[s["name"]].append(e["target"])
    color, found = {}, []
    def dfs(u, path):
        color[u] = 1
        for v in adj[u]:
            if color.get(v) == 1:
                found.append(path + [u, v])
            elif not color.get(v):
                dfs(v, path + [u])
        color[u] = 2
    for s in list(adj):
        if not color.get(s):
            dfs(s, [])
    return found


# ---------------------------------------------------------------- artifact lookup (AC-GT23)

def flow_edges(graph):
    """(producer, artifact, consumer) triples where a `next` edge joins producer to consumer
    and the artifact is an output of the producer and an input of the consumer."""
    by = index_skills(graph)
    out = []
    declared = {(h["from"], h["to"]): h["artifacts"] for h in next_handoffs(graph)}
    for s in graph["skills"]:
        if s["name"] == gtas.ROUTER:
            continue
        for e in s["edges"] or []:
            if e["type"] == "next" and e["target"] in by and e["target"] != gtas.ROUTER:
                arts = declared.get((s["name"], e["target"]))
                if arts is None:
                    arts = [a for a in s["outputs"] if a in by[e["target"]]["inputs"]]
                for a in arts:
                    out.append((s["name"], a, e["target"], e["when"]))
    return out


def step_nodes(graph):
    """Lookup steps. A skill without operations is one step (skill, None) with its inputs and outputs.
    A skill with operations is one step per operation, (skill, operation), with that operation's
    inputs and outputs, so packing a textured mesh never counts as cleaning it."""
    nodes = {}
    for s in graph["skills"]:
        if s["name"] == gtas.ROUTER:
            continue
        ops = operations_of(s)
        if ops:
            for op in ops:
                nodes[(s["name"], op["id"])] = (list(op.get("inputs") or []), list(op.get("outputs") or []))
        else:
            nodes[(s["name"], None)] = (list(s["inputs"]), list(s["outputs"]))
    return nodes


def step_label(node):
    return node[0] if node[1] is None else f"{node[0]}#{node[1]}"


def step_flow(graph):
    """Directed links between lookup steps: (producer step, artifact handed, consumer step)."""
    by = index_skills(graph)
    nodes = step_nodes(graph)
    links = []
    for prod, art, cons, _ in flow_edges(graph):
        edge_op = None
        for h in next_handoffs(graph):
            if h["from"] == prod and h["to"] == cons:
                edge_op = h.get("operation")
        p_steps = [n for n in nodes if n[0] == prod and art in nodes[n][1]]
        c_steps = []
        for n in nodes:
            if n[0] != cons:
                continue
            if edge_op and n[1] and n[1] != edge_op:
                continue
            if art in nodes[n][0]:
                c_steps.append(n)
        for p in p_steps:
            for c in c_steps:
                links.append((p, art, c))
    # Operations of one skill are separate steps. A forward handoff inside a skill links them when
    # one operation produces an artifact another operation of the same skill takes (pack -> validate).
    for s in graph["skills"]:
        ops = operations_of(s)
        for a_op in ops:
            for b_op in ops:
                if a_op is b_op or _truthy(a_op.get("terminal")):
                    continue
                for art in a_op.get("outputs") or []:
                    if art in (b_op.get("inputs") or []):
                        link = ((s["name"], a_op["id"]), art, (s["name"], b_op["id"]))
                        if link not in links:
                            links.append(link)
    return links


def lookup(graph, have, need, max_skills=3):
    """Chains that turn artifact `have` into artifact `need`, following the graph's `next` edges and
    the declared handoff artifacts and operations. A chain lists skill names (an operation step is
    shown as skill#operation). Chains are shortest first; parallel chains are alternatives."""
    if have == need:
        return {"outcome": "already-have", "chains": [], "alternatives": {}, "engine_builtin": {}}
    by = index_skills(graph)
    nodes = step_nodes(graph)
    links = step_flow(graph)
    starts = [n for n, (ins, _) in nodes.items() if have in ins]
    found = []
    frontier = [([s], {have}) for s in starts]
    while frontier:
        chain, seen = frontier.pop(0)
        outs = set(nodes[chain[-1]][1])
        if need in outs:
            found.append(chain)
            continue
        for p, art, c in links:
            if p == chain[-1] and c not in chain and art not in seen:
                if len(chain) + 1 > max_skills:
                    continue
                frontier.append((chain + [c], seen | outs | {art}))
    best = min((len(c) for c in found), default=None)
    chains = []
    for c in found:
        if len(c) == best:
            labels = [step_label(n) for n in c]
            if labels not in chains:
                chains.append(labels)
    alts, builtin = {}, {}
    for c in chains:
        for label in c:
            s = label.split("#")[0]
            a = sorted({e["target"] for e in by[s]["edges"] or [] if e["type"] == "alternative"})
            bb = sorted({e["target"].split(":", 1)[1] for e in by[s]["edges"] or [] if e["type"] == "engine-builtin"})
            if a:
                alts[s] = a
            if bb:
                builtin[s] = bb
    return {"outcome": "skill" if chains else "no-skill", "chains": chains,
            "alternatives": alts, "engine_builtin": builtin}


def plain_chains(result):
    """Skill names only, operation suffix dropped, consecutive duplicates removed."""
    out = []
    for c in result["chains"]:
        names = []
        for label in c:
            n = label.split("#")[0]
            if not names or names[-1] != n:
                names.append(n)
        if names not in out:
            out.append(names)
    return out


def lookup_table(graph):
    arts = list(graph["artifacts"])
    rows = []
    for have in arts:
        for need in arts:
            if have == need:
                continue
            r = lookup(graph, have, need)
            if r["outcome"] == "skill":
                rows.append({"have": have, "need": need, **r, "skills": plain_chains(r)})
    return rows


# ---------------------------------------------------------------- docs: routing.md and agent-guide.md

def router_table_rows(graph):
    """Rows of the router's generated 'I have X, I need Y' table: (have, skill, operation or None, outputs)."""
    rows = []
    for a in graph["artifacts"]:
        for s in graph["skills"]:
            ops = operations_of(s)
            if ops:
                for op in ops:
                    if a in (op.get("inputs") or []):
                        rows.append((a, s["name"], op["id"], list(op.get("outputs") or [])))
            elif a in s["inputs"]:
                rows.append((a, s["name"], None, list(s["outputs"])))
    return rows


def lookup_vs_router_table(graph):
    """AC-GT23: every row of the router's generated 'I have X, I need Y' table must be a one-step
    chain in the lookup; skills with operations are compared per operation. Returns mismatches."""
    bad = []
    for a, skill, op, outs in router_table_rows(graph):
        label = skill if op is None else f"{skill}#{op}"
        for o in outs:
            if o == a:
                continue
            chains = lookup(graph, a, o)["chains"]
            if [label] not in chains:
                bad.append(f"{a} -> {label} -> {o}: lookup gives {chains}")
    return bad


def code(s):
    return "`" + s + "`"


def recovery_rows(graph):
    rows = []
    for s in graph["skills"]:
        for r in s.get("recovery") or []:
            rows.append((s["name"], r["error"], r["means"], r["then"]))
    return rows


def then_text(then):
    if then == "fix":
        return "fix with this skill's own steps"
    if then == "human":
        return "hand back to the human"
    if then.startswith("engine:"):
        return f"engine built-in ({then.split(':', 1)[1]})"
    return code(then)


def fallback_text(skill, fb):
    """Fallback plus the condition of the matching alternative or engine-builtin edge, if there is one."""
    text = then_text(fb)
    for e in skill["edges"] or []:
        if e["type"] in ("alternative", "engine-builtin") and e["target"] == fb:
            return f"{text}: {e['when']}"
    return text


def recovery_table(graph):
    fb = {s["name"]: s.get("fallback") for s in graph["skills"]}
    by_name = index_skills(graph)
    L = ["| Skill | Error or symptom (from the skill) | What it means | Next step | Skill fallback |",
         "| --- | --- | --- | --- | --- |"]
    for name, err, means, then in recovery_rows(graph):
        L.append(f"| {code(name)} | {err} | {means} | {then_text(then)} | {fallback_text(by_name[name], fb[name] or 'human')} |")
    return "\n".join(L)


def cases_by_id():
    return {c["id"]: c for c in eval_cases()}


def near_miss_table(graph):
    cases = cases_by_id()
    L = ["| Eval case | Prompt | Expected first skill | Near miss | Why it routes this way |",
         "| --- | --- | --- | --- | --- |"]
    for p in graph["near_miss_pairs"]:
        c = cases[p["eval_id"]]
        L.append(f"| {p['eval_id']} | {c['prompt']} | {code(p['expected'])} | {code(p['near_miss'])} | {p['why']} |")
    return "\n".join(L)


def outcome_of(case):
    return "skill" if case["first"] != "none" else case.get("none_outcome", "engine-feature")


def outcome_table():
    L = ["| Eval case | Subset | Expected first | Outcome |", "| --- | --- | --- | --- |"]
    for c in eval_cases():
        L.append(f"| {c['id']} | {c.get('subset', 'routing')} | {code(c['first'])} | {outcome_of(c)} |")
    return "\n".join(L)


def routing_md(graph):
    sc = statechart(graph)
    L = [f"<!-- {GEN} -->", "", "# Routing: how a request reaches a skill", "",
         "For agents and people. The single source is [`graph.yaml`](../graph.yaml); the same data is in "
         f"[`{ROUTING_JSON}`](../{ROUTING_JSON}) for the page. Protocol for using skills: "
         "[agent-guide.md](agent-guide.md).", "",
         "## Decision statechart", "",
         "Every request starts at `Start` and ends in exactly one outcome: a skill (`Skill`), the engine's own "
         "feature (`EngineFeature`), or no skill applies (`NoSkill`). `Next` continues a chain and is not a new decision. "
         f"Decisions from start to the first outcome are limited to {sc['max_decisions_to_outcome']} "
         "(built-in check, goal, engine, constraint).", "",
         statechart_mermaid(graph), "",
         "## Order of checks", ""]
    for i, st in enumerate(graph["router_steps"]):
        L.append(f"{i}. **{st['title']}.** {st['ask']} {st['do']}.")
    L += ["", "## Ties and alternatives", "",
          "- If more than one skill is left after the engine step, use the `when` line of the `alternative` edges "
          "between them. Each `when` names the case that picks the other skill.",
          "- If the cases overlap, load the skill whose trigger matches the request most closely and say why.",
          "- A skill whose engines list has `any` fits every engine. A skill that lists only some engines fits only those.",
          "- Stop when no edge's `when` matches.", "",
          "## Hops", "",
          "- Decisions: at most " + str(sc["max_decisions_to_outcome"]) + " to the first outcome.",
          "- Chains: a chain of `next` edges is at most 3 skills long in the artifact lookup. Longer chains mean the "
          "request mixes goals; split it.", "",
          "## Near-miss pairs", "",
          "Pairs drawn from the eval set. The expected first skill is the eval's label.", "",
          near_miss_table(graph), "",
          "## Outcome per eval prompt", "", outcome_table(), ""]
    return "\n".join(L)


def agent_guide_md(graph, exs):
    L = [f"<!-- {GEN} -->", "", "# Agent guide: using these skills robustly", "",
         "The long form of the protocol in [`AGENTS.md`](../AGENTS.md). Both are generated from "
         "[`graph.yaml`](../graph.yaml), so they can't disagree. Routing decisions: [routing.md](routing.md).", "",
         "## 1. Pre-flight", "",
         "1. Name the engine and its version (Godot 4.x, Unity 6, Unreal, web/three.js, custom C/C++). Skills note "
         "version differences, for example Godot 4.7 and Meshopt.",
         f"2. Load [`{gtas.ROUTER}`](../{skill_path(gtas.ROUTER)}) first.",
         "3. Check the built-in table. If the engine already does the job, use it and load no skill.",
         "4. Before calling a skill, check that its input artifacts exist. If one is missing, run the skill that "
         "produces it first (`requires` edge or the artifact lookup).", "",
         "## 2. Chaining", "",
         "- Follow a skill's `next` edges only when their `when` matches the output you have.",
         "- Keep a chain to 3 skills. If it needs more, split the request.",
         "- Never call both skills joined by a `conflicts` edge." +
         (" There are no `conflicts` edges in this pack today." if not any(
             e["type"] == "conflicts" for s in graph["skills"] for e in s["edges"] or []) else ""),
         "- Hand off exactly the artifact the next skill reads, in a format it can read.", "",
         "## 3. Failure recovery", "",
         "### General", "",
         "| What happened | Do this |", "| --- | --- |",
         "| A tool returns an error | Find the error string in the table below. Apply its fix. Don't retry the same command unchanged. |",
         "| A required input is missing | Go back one step: run the skill that produces it, then continue. |",
         "| The output is the wrong artifact type | Stop the chain. Check the skill's outputs in the table and pick the skill whose output is what the next step needs. |",
         "| A Not-for hit, before or mid-chain | Switch to the skill in the `(use …)` clause. If it says engine built-in, stop and use the engine. |",
         "| Nothing matches | Say no skill applies and answer from the engine's own docs. |", "",
         "### Per skill", "", recovery_table(graph), "",
         "## 4. Stop rules: hand back to the human", ""]
    for r in graph["stop_rules"]:
        L.append(f"- **{r['topic'].capitalize()}:** {r['rule']}.")
    L += ["", "## 5. Self-check after each call", "",
          "- Confirm the output exists and is the artifact type the next skill expects (see artifact contracts in "
          "[`AGENTS.md`](../AGENTS.md)).",
          "- Run the skill's own verification step. For glTF, `gltf-transform validate` after each tool that writes it.",
          "- If the check fails, go to failure recovery. Don't pass a bad artifact on.", "",
          "## 6. Don't invent, and cite", "",
          "- Copy commands from the skill. Don't invent flags, versions, APIs or URLs.",
          "- Keep any **unverified** or **reconstructed** label the skill has.",
          "- Cite the skill by name and path for each step.", "",
          "## 7. Worked examples", "",
          "Each goes from the user's sentence to the first action to the finished output. Example 08 is negative.", ""]
    for f, t, k, chain in exs:
        L.append(f"- [{t}](../examples/{f})" + (" (negative: no skill, engine built-in)" if k == "negative" else ""))
    return "\n".join(L) + "\n"


def skills_json(graph):
    """Per-skill data for the page: no eval data."""
    names = [s["name"] for s in graph["skills"]]
    inc = incoming(graph)
    skills = []
    for s in graph["skills"]:
        desc = description(s["name"])
        sentence, use = not_for(desc)
        skills.append({
            "name": s["name"], "path": skill_path(s["name"]), "stage": s["stage"], "engines": s["engines"],
            "trigger": s["trigger"], "description": desc, "not_for": sentence, "not_for_use": use,
            "inputs": s["inputs"], "outputs": s["outputs"],
            **({"operations": [{**{k: v for k, v in op.items() if k != "terminal"},
                                "terminal": _truthy(op.get("terminal"))} for op in s["operations"]]}
               if s.get("operations") else {}),
            **({"fallback": s["fallback"]} if s.get("fallback") else {}),
            "edges": [{"type": e["type"], "target": e["target"], "when": e["when"],
                       **({"artifact": e["artifact"]} if e.get("artifact") else {}),
                       **({"operation": e["operation"]} if e.get("operation") else {})} for e in s["edges"] or []],
            "incoming": inc[s["name"]],
            "calls": [{"prompt": c["prompt"], "action": c["action"]} for c in s.get("calls") or []],
            "recovery": [{"error": r["error"], "means": r["means"], "then": r["then"]} for r in s.get("recovery") or []],
        })
    data = {"schema_version": SCHEMA_VERSION, "generated_by": "tools/generate.py from graph.yaml and skills/*/SKILL.md",
            "stages": graph["stages"], "engines": graph["engines"], "skills": skills}
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- next-edge artifacts and stage DAG (AC-GT30)

def artifact_list(value):
    if value is None:
        return []
    return list(value) if isinstance(value, list) else [value]


def next_handoffs(graph):
    """Skill-to-skill next edges with the artifact(s) they hand over."""
    out = []
    for s in graph["skills"]:
        if s["name"] == gtas.ROUTER:
            continue
        for e in s["edges"] or []:
            if e["type"] == "next" and e["target"] != gtas.ROUTER:
                h = {"from": s["name"], "to": e["target"],
                     "artifacts": artifact_list(e.get("artifact")), "when": e["when"]}
                if e.get("operation"):
                    h["operation"] = e["operation"]
                out.append(h)
    return out


def _truthy(v):
    return v is True or str(v).lower() == "true"


def operations_of(skill):
    return skill.get("operations") or []


def op_node(skill, op):
    return f"{skill}#{op}"


def stage_graph(graph):
    """Artifact-stage graph. Nodes are artifacts plus (skill#operation) for skills modelled per
    operation. A skill-to-skill next edge hands over artifact(s); the receiving skill turns each into
    what it produces (for skills with operations: the operation named on the edge, else the operation
    that takes the artifact). A terminal operation (validation) produces its output and nothing
    leaves it. Edges that keep the same artifact are not stage changes and are left out."""
    by = index_skills(graph)
    nodes, edges, problems = set(), [], []

    def add(u, v, **meta):
        nodes.add(u)
        nodes.add(v)
        e = {"from": u, "to": v, **meta}
        if e not in edges:
            edges.append(e)

    for h in next_handoffs(graph):
        target = by[h["to"]]
        source = by[h["from"]]
        ops = operations_of(target)
        src_outputs = list(source["outputs"]) + [o for op in operations_of(source) for o in op.get("outputs") or []]
        for a in h["artifacts"]:
            if a not in src_outputs:
                problems.append(f"next edge {h['from']} -> {h['to']} hands over {a}, which {h['from']} doesn't produce")
            if ops:
                if h.get("operation"):
                    chosen = [o for o in ops if o["id"] == h["operation"]]
                    if not chosen:
                        problems.append(f"next edge {h['from']} -> {h['to']}: unknown operation {h['operation']}")
                else:
                    chosen = [o for o in ops if a in (o.get("inputs") or [])]
                if len(chosen) != 1:
                    problems.append(f"next edge {h['from']} -> {h['to']} ({a}) matches {len(chosen)} operations; "
                                    "declare operation: on the edge")
                    continue
                op = chosen[0]
                if a not in (op.get("inputs") or []):
                    problems.append(f"next edge {h['from']} -> {h['to']} hands over {a}, which operation "
                                    f"{h['to']}#{op['id']} doesn't take")
                node = op_node(h["to"], op["id"])
                add(a, node, via=h["to"], operation=op["id"])
                # A terminal operation (validate) still writes its output; it just never produces an
                # earlier artifact, so the stage only moves forward from here.
                for o in op.get("outputs") or []:
                    add(node, o, via=h["to"], operation=op["id"], terminal=_truthy(op.get("terminal")))
            else:
                if a not in target["inputs"]:
                    problems.append(f"next edge {h['from']} -> {h['to']} hands over {a}, which {h['to']} doesn't take")
                outs = [o for o in target["outputs"] if o != a]
                for o in outs:
                    add(a, o, via=h["to"])
    for s in graph["skills"]:
        for op in operations_of(s):
            node = op_node(s["name"], op["id"])
            nodes.add(node)
            for a in op.get("inputs") or []:
                if a != node:
                    e = {"from": a, "to": node, "via": s["name"], "operation": op["id"]}
                    if e not in edges:
                        edges.append(e)
                    nodes.add(a)
            for o in op.get("outputs") or []:
                e = {"from": node, "to": o, "via": s["name"], "operation": op["id"],
                     "terminal": _truthy(op.get("terminal"))}
                if e not in edges:
                    edges.append(e)
                nodes.add(o)
    return sorted(nodes), edges, problems


def stage_cycles(graph):
    nodes, edges, _ = stage_graph(graph)
    adj = collections_defaultdict(list)
    for e in edges:
        adj[e["from"]].append(e["to"])
    color, found = {}, []
    def dfs(u, path):
        color[u] = 1
        for v in adj[u]:
            if color.get(v) == 1:
                found.append(path + [u, v])
            elif not color.get(v):
                dfs(v, path + [u])
        color[u] = 2
    for n in list(nodes) + list(adj):
        if not color.get(n):
            dfs(n, [])
    return found


def stage_export(graph):
    nodes, edges, _ = stage_graph(graph)
    return {"nodes": nodes, "edges": edges,
            "operations": {s["name"]: [{**{k: v for k, v in op.items() if k != "terminal"},
                                        "terminal": _truthy(op.get("terminal"))} for op in s["operations"]]
                           for s in graph["skills"] if s.get("operations")},
            "rule": "Nodes are artifacts plus skill#operation for skills modelled per operation. An edge means a next edge hands over an artifact and the receiving skill (or its named operation) produces the next one. A terminal operation such as validate inspects the file and writes it as glb.validated; it never produces an earlier artifact. Edges that keep the same artifact are not stage changes. This graph must be a DAG. Router-to-skill next edges are not part of it: they carry the request, not an artifact."}
