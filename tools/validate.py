#!/usr/bin/env python3
"""Check the pack: graph, skills, examples, links, eval set and generated blocks.

  python3 tools/validate.py

Exits 1 on any failure. Standard library only. Each check names the
acceptance criterion it covers (AC-GT1 ... AC-GT9).
"""
import collections
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gtas  # noqa: E402
import generate  # noqa: E402

EDGE_TYPES = {"requires", "next", "alternative", "conflicts", "engine-builtin"}
SECTIONS = ["Task", "Decision", "Chain", "Commands", "Expected output", "Verify"]
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
errors = []
passed = []


def fail(check, msg):
    errors.append(f"[{check}] {msg}")


def check(name):
    def deco(fn):
        before = len(errors)
        fn()
        if len(errors) == before:
            passed.append(name)
        return fn
    return deco


graph = gtas.load_graph()
skills = {s["name"]: s for s in graph["skills"]}
dirs = gtas.skill_dirs()
engines = set(graph["engines"])
artifacts = set(graph["artifacts"])
stages = {s["id"] for s in graph["stages"]}


@check("AC-GT1 graph lists every skill folder, and every target resolves")
def _gt1():
    for d in dirs:
        if d not in skills:
            fail("AC-GT1", f"skills/{d} is missing from graph.yaml")
    for name, s in skills.items():
        if name not in dirs:
            fail("AC-GT1", f"graph.yaml lists {name}, but skills/{name}/SKILL.md doesn't exist")
        if s["stage"] not in stages:
            fail("AC-GT1", f"{name}: unknown stage {s['stage']}")
        for eng in s["engines"]:
            if eng not in engines:
                fail("AC-GT1", f"{name}: unknown engine {eng}")
        for a in s["inputs"] + s["outputs"]:
            if a not in artifacts:
                fail("AC-GT1", f"{name}: artifact {a} isn't declared under artifacts")
        for e in s["edges"] or []:
            if e["type"] not in EDGE_TYPES:
                fail("AC-GT1", f"{name}: unknown edge type {e['type']}")
            t = e["target"]
            if e["type"] == "engine-builtin":
                if not (t.startswith("engine:") and t.split(":", 1)[1] in engines - {"any"}):
                    fail("AC-GT1", f"{name}: engine-builtin target must be engine:<engine>, got {t}")
            elif t not in skills:
                fail("AC-GT1", f"{name}: edge target {t} isn't a skill folder")
            elif t == name:
                fail("AC-GT1", f"{name}: edge points at itself")


@check("AC-GT2 every next/requires edge has a matching artifact on both ends")
def _gt2():
    for name, s in skills.items():
        if name == gtas.ROUTER:
            continue  # the router routes by intent, not by artifact
        for e in s["edges"] or []:
            t = skills.get(e["target"])
            if not t:
                continue
            if e["type"] == "next" and not set(s["outputs"]) & set(t["inputs"]):
                fail("AC-GT2", f"{name} -next-> {t['name']}: no output of {name} is an input of {t['name']}")
            if e["type"] == "requires" and not set(t["outputs"]) & set(s["inputs"]):
                fail("AC-GT2", f"{name} -requires-> {t['name']}: no output of {t['name']} is an input of {name}")


@check("AC-GT3 alternative and conflicts edges are symmetric")
def _gt3():
    for name, s in skills.items():
        for e in s["edges"] or []:
            if e["type"] in ("alternative", "conflicts") and e["target"] in skills:
                back = [x for x in skills[e["target"]]["edges"] or []
                        if x["type"] == e["type"] and x["target"] == name]
                if not back:
                    fail("AC-GT3", f"{name} -{e['type']}-> {e['target']} has no matching edge back")


@check("AC-GT4 every edge has a 'when' of 1-120 characters")
def _gt4():
    for name, s in skills.items():
        for e in s["edges"] or []:
            w = (e.get("when") or "").strip()
            if not w or len(w) > 120:
                fail("AC-GT4", f"{name} -> {e['target']}: 'when' is {len(w)} characters")


@check("AC-GT5 generated blocks match graph.yaml")
def _gt5():
    for path, new in generate.render_all().items():
        with open(path, encoding="utf-8") as fh:
            if fh.read() != new:
                fail("AC-GT5", f"{os.path.relpath(path, gtas.ROOT)} is out of date; run python3 tools/generate.py")


@check("AC-GT6 frontmatter passes the Agent Skills rules and has a 'Not for … (use …)' clause")
def _gt6():
    for d in dirs:
        path, text, meta = gtas.read_skill(d)
        name, desc = meta.get("name", ""), meta.get("description", "")
        if name != d:
            fail("AC-GT6", f"{d}: name '{name}' must equal the folder name")
        if not NAME_RE.match(name) or len(name) > 64:
            fail("AC-GT6", f"{d}: name must be lowercase letters, digits and single hyphens, max 64")
        if not desc or len(desc) > 1024:
            fail("AC-GT6", f"{d}: description must be 1-1024 characters (is {len(desc)})")
        if ": " in desc or " #" in desc or desc[:1] in "\"'[{&*!|>%@`":
            fail("AC-GT6", f"{d}: description must be a plain YAML scalar (no ': ', ' #', or a leading quote)")
        if not desc.startswith("Use "):
            fail("AC-GT6", f"{d}: description should open with the trigger ('Use when …' / 'Use first …')")
        clauses = re.findall(r"Not for [^()]*\(use ([^)]*)\)", desc)
        if not clauses:
            fail("AC-GT6", f"{d}: description needs a 'Not for … (use …)' clause")
        elif not any("engine built-in" in c or any(re.search(rf"\b{re.escape(n)}\b", c) for n in dirs)
                     for c in clauses):
            fail("AC-GT6", f"{d}: the '(use …)' clause must name a skill in this pack or 'engine built-in'")


def parse_examples():
    out = []
    folder = os.path.join(gtas.ROOT, "examples")
    for f in sorted(os.listdir(folder)):
        if f.endswith(".md") and f != "README.md":
            with open(os.path.join(folder, f), encoding="utf-8") as fh:
                out.append((f, fh.read()))
    return out


def skill_corpus():
    lines = set()
    for d in dirs:
        _, text, _ = gtas.read_skill(d)
        for line in text.splitlines():
            lines.add(normalize(line))
            for span in re.findall(r"`([^`]+)`", line):  # inline code counts as a whole line
                lines.add(normalize(span))
    return lines


def normalize(line):
    line = re.sub(r"\s+#\s.*$", "", line)   # trailing shell comment
    line = re.sub(r"\s+//\s.*$", "", line)  # trailing JS/C comment
    return " ".join(line.split())


@check("AC-GT7 8+ examples, one negative, required sections, every skill covered")
def _gt7():
    exs = parse_examples()
    if len(exs) < 8:
        fail("AC-GT7", f"need at least 8 examples, found {len(exs)}")
    if not any(re.search(r"^Type: negative\s*$", t, re.M) for _, t in exs):
        fail("AC-GT7", "need at least one example with 'Type: negative'")
    covered = set()
    for f, text in exs:
        heads = re.findall(r"^## (.+)$", text, re.M)
        if heads != SECTIONS:
            fail("AC-GT7", f"examples/{f}: sections must be {SECTIONS}, found {heads}")
        if "../skills/game-tech-router/SKILL.md" not in text.split("## Chain")[0]:
            fail("AC-GT7", f"examples/{f}: the Decision must link the router")
        for _, _, _, chain in [e for e in generate.examples() if e[0] == f]:
            covered.update(chain)
    missing = sorted(set(dirs) - covered - {gtas.ROUTER})
    if missing:
        fail("AC-GT7", "skills not used in any example Chain: " + ", ".join(missing))


@check("Examples: every code line is copied from a SKILL.md (no invented commands)")
def _verbatim():
    corpus = skill_corpus()
    for f, text in parse_examples():
        for block in re.findall(r"^```[a-z]*\n(.*?)^```", text, re.M | re.S):
            for line in block.splitlines():
                n = normalize(line)
                if not n or n.startswith("#") or n.startswith("//"):
                    continue
                if n not in corpus:
                    fail("verbatim", f"examples/{f}: code line not found in any SKILL.md: {line.strip()}")


@check("AC-GT9 every skill within 3 hops of the router, no orphans")
def _gt9():
    adj = collections.defaultdict(set)
    incoming = collections.Counter()
    for name, s in skills.items():
        for e in s["edges"] or []:
            if e["target"] in skills:
                adj[name].add(e["target"])
                incoming[e["target"]] += 1
    dist = {gtas.ROUTER: 0}
    queue = collections.deque([gtas.ROUTER])
    while queue:
        cur = queue.popleft()
        for nxt in adj[cur]:
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                queue.append(nxt)
    for name in skills:
        if name == gtas.ROUTER:
            continue
        if dist.get(name, 99) > 3:
            fail("AC-GT9", f"{name} is {dist.get(name, 'not')} hops from the router (max 3)")
        if not incoming[name]:
            fail("AC-GT9", f"{name} has no incoming edge (orphan)")


@check("Links: every relative Markdown link resolves")
def _links():
    tracked = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
                             cwd=gtas.ROOT, capture_output=True, text=True).stdout.split()
    for rel in tracked:
        path = os.path.join(gtas.ROOT, rel)
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            text = re.sub(r"```.*?```", "", fh.read(), flags=re.S)
        for target in re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|href|srcset)="([^"]+)"', text):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            dest = os.path.normpath(os.path.join(os.path.dirname(path), target.split("#")[0]))
            if not os.path.exists(dest):
                fail("links", f"{rel}: broken link {target}")


@check("Eval set: 20 prompts with a valid expected first skill")
def _evals():
    data = gtas.load_yaml(os.path.join(gtas.ROOT, "evals", "routing.yaml"))
    cases = data["cases"]
    if len(cases) != 20:
        fail("eval", f"evals/routing.yaml must have 20 cases, has {len(cases)}")
    ids = set()
    for c in cases:
        if c["id"] in ids:
            fail("eval", f"duplicate case id {c['id']}")
        ids.add(c["id"])
        for name in [c["first"]] + (c.get("chain") or []):
            if name != "none" and name not in skills:
                fail("eval", f"{c['id']}: unknown skill {name}")


@check("Hygiene: no private paths or real-looking keys in tracked text")
def _hygiene():
    files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                           cwd=gtas.ROOT, capture_output=True, text=True).stdout.split()
    bad = re.compile(r"(/Users/[A-Za-z]|/home/[a-z]+/|[A-Za-z]:\\Users\\[A-Za-z]|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,})")
    for rel in files:
        if rel.startswith("assets/") and rel.endswith(".png"):
            continue
        path = os.path.join(gtas.ROOT, rel)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except UnicodeDecodeError:
            continue
        for m in bad.finditer(text):
            if rel == "tools/validate.py":
                continue
            fail("hygiene", f"{rel}: looks like a private path or key: {m.group(0)[:12]}…")


def main():
    for p in passed:
        print(f"PASS  {p}")
    for e in errors:
        print(f"FAIL  {e}")
    print(f"\n{len(passed)} checks passed, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
