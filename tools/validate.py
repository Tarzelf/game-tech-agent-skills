#!/usr/bin/env python3
"""Check the pack: graph, skills, examples, links, eval set and generated blocks.

  python3 tools/validate.py

Exits 1 on any failure. Standard library only. Each check names the
acceptance criterion it covers (AC-GT1 ... AC-GT18).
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
SECTIONS = ["Task", "Decision", "First action", "Chain", "Commands", "Expected output", "Verify"]
DESC_MAX = 300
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


def read(rel):
    with open(os.path.join(gtas.ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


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
        if not os.path.exists(path):
            fail("AC-GT5", f"{os.path.relpath(path, gtas.ROOT)} is missing; run python3 tools/generate.py")
            continue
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
        if not desc or len(desc) > DESC_MAX:
            fail("AC-GT6", f"{d}: description must be 1-{DESC_MAX} characters (is {len(desc)})")
        if desc.count("Not for ") != 1:
            fail("AC-GT6", f"{d}: description needs exactly one 'Not for X (use Y)' line")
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
        if not re.search(r"^The user says:\n\n> .+", text.split("## Decision")[0], re.M):
            fail("AC-GT7", f"examples/{f}: Task must quote the user's sentence after 'The user says:'")
        if not re.search(r"## First action\n\n.+game-tech-router", text):
            fail("AC-GT7", f"examples/{f}: First action must say the agent loads game-tech-router first")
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
    tracked = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.md", "llms.txt"],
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


@check("Eval set: 40+ prompts, mostly near misses, valid expected skills")
def _evals():
    data = gtas.load_yaml(os.path.join(gtas.ROOT, "evals", "routing.yaml"))
    cases = data["cases"]
    if len(cases) < 40:
        fail("eval", f"evals/routing.yaml needs 40+ cases, has {len(cases)}")
    near = sum(1 for c in cases if c.get("near_miss") in skills)
    if near * 10 < len(cases) * 7:
        fail("eval", f"most cases should be near misses between sibling skills ({near}/{len(cases)} name one in near_miss)")
    if f"holds {len(cases)} task prompts" not in read("README.md"):
        fail("eval", f"README must say the eval holds {len(cases)} task prompts")
    ids = set()
    for c in cases:
        if c["id"] in ids:
            fail("eval", f"duplicate case id {c['id']}")
        ids.add(c["id"])
        for name in [c["first"]] + (c.get("chain") or []) + [c.get("near_miss") or "none"]:
            if name != "none" and name not in skills:
                fail("eval", f"{c['id']}: unknown skill {name}")


@check("Orphans: every skill has at least one edge besides the router's")
def _orphans():
    linked = collections.Counter()
    for s in graph["skills"]:
        if s["name"] == gtas.ROUTER:
            continue
        for e in s["edges"] or []:
            linked[s["name"]] += 1
            if e["target"] in skills:
                linked[e["target"]] += 1
    for name in dirs:
        if name != gtas.ROUTER and not linked[name]:
            fail("orphans", f"{name} has no edges in graph.yaml (only the router points at it)")


@check("Router stays thin: hand-written lines are few, the rest is generated")
def _router_thin():
    _, text, _ = gtas.read_skill(gtas.ROUTER)
    body = re.sub(r"<!-- BEGIN GENERATED: (\S+) -->.*?<!-- END GENERATED: \1 -->", "", text, flags=re.S)
    lines = [ln for ln in body.splitlines() if ln.strip()]
    if len(lines) > 45:
        fail("router", f"router has {len(lines)} hand-written lines (max 45); put relations in graph.yaml")


@check("AC-GT11/13/14 installer: local clone only, no sudo or network, under 150 lines")
def _installer():
    text = read("install.sh")
    code = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    if len(text.splitlines()) >= 150:
        fail("AC-GT14", f"install.sh has {len(text.splitlines())} lines; the limit is 149")
    for word in ("sudo", "curl", "wget", "nc ", "ssh"):
        if any(re.search(rf"(^|[\s;|&(]){re.escape(word)}", ln) for ln in code):
            fail("AC-GT14", f"install.sh must not use '{word.strip()}'")
    for flag in ("--project", "--user", "--only", "--uninstall", "--dry-run", "--target"):
        if flag not in text:
            fail("AC-GT11", f"install.sh must support {flag}")
    if not os.access(os.path.join(gtas.ROOT, "install.sh"), os.X_OK):
        fail("AC-GT11", "install.sh must be executable (git update-index --chmod=+x)")


SHELL_PIPE = re.compile(
    r"(curl|wget)\b[^\n]*\|\s*((sudo|env|command|exec)\s+(-\S+\s+)*)*(ba|z|da|k)?sh\b"
    r"|\b(ba|z|da|k)?sh\s+<\(\s*(curl|wget)"
    r"|\b(ba|z|da|k)?sh\s+-c\s+[\"']?\$\(\s*(curl|wget)"
    r"|raw\.githubusercontent\.com/[^\s]*/(main|master|HEAD)/[^\s]*install",
    re.I)
SHOULD_MATCH = ["curl -fsSL https://x.test/i.sh | sh", "curl -s x | sudo bash", "wget -qO- x | env sh",
                "bash <(curl -s x)", 'sh -c "$(curl -fsSL x)"',
                "https://raw.githubusercontent.com/o/r/main/install.sh"]
SHOULD_PASS = ["curl -LO https://github.com/o/r/releases/download/v1/a.zip", "npx skills add o/r@v1.0.0",
               "git clone --depth 1 --branch v1.0.0 https://github.com/o/r && ./r/install.sh"]


@check("Supply chain: no curl|sh, no main-branch installer URL, installs pinned to a tag")
def _supply():
    files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                           cwd=gtas.ROOT, capture_output=True, text=True).stdout.split()
    pipe = SHELL_PIPE
    for s in SHOULD_MATCH:
        if not SHELL_PIPE.search(s):
            fail("supply", f"self-test: the pattern should flag: {s}")
    for s in SHOULD_PASS:
        if SHELL_PIPE.search(s):
            fail("supply", f"self-test: the pattern should allow: {s}")
    for rel in files:
        if rel.endswith((".png",)) or not os.path.isfile(os.path.join(gtas.ROOT, rel)):
            continue
        if rel == "tools/validate.py":
            continue
        try:
            text = read(rel)
        except UnicodeDecodeError:
            continue
        if pipe.search(text):
            fail("supply", f"{rel}: pipes a download into a shell or points at the main-branch installer")
    readme = read("README.md")
    first = re.search(r"```[a-z]*\n(.*?)```", readme, re.S)
    want = "npx skills add Tarzelf/game-tech-agent-skills@v1.0.0"
    if not first or first.group(1).strip() != want:
        fail("AC-GT15", f"the README's first code block must be exactly: {want}")
    if "git clone --depth 1 --branch v1.0.0 " not in readme:
        fail("supply", "README must show the pinned clone install")
    if readme.count("<details>") != 1:
        fail("AC-GT15", "per-agent options must fold into a single <details>")


def png_size(rel):
    with open(os.path.join(gtas.ROOT, rel), "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


@check("AC-GT16/17 banner: dark and light SVGs, no outside URLs, <picture>, social-preview.png 1280x640")
def _banner():
    for name in ("banner-dark.svg", "banner-light.svg"):
        text = read(f"assets/{name}")
        stripped = text.replace('xmlns="http://www.w3.org/2000/svg"', "")
        if re.search(r"https?:|//|href|@import|<script|<image|url\(\s*['\"]?[^#)]", stripped):
            fail("AC-GT16", f"assets/{name} refers to something outside the file")
        if 'viewBox="0 0 1280 400"' not in text:
            fail("AC-GT16", f"assets/{name} must use viewBox 0 0 1280 400")
    if png_size("assets/social-preview.png") != (1280, 640):
        fail("AC-GT16", f"assets/social-preview.png must be a 1280x640 PNG (is {png_size('assets/social-preview.png')})")
    readme = read("README.md")
    for need in ('<picture>', 'prefers-color-scheme: dark', 'prefers-color-scheme: light',
                 'assets/banner-dark.svg', 'assets/banner-light.svg'):
        if need not in readme:
            fail("AC-GT17", f"README is missing {need}")
    n = len(graph["skills"])
    if f"**{n} connected skills" not in readme:
        fail("AC-GT18", f"the README pitch must state the real skill count ({n})")


@check("Agent outputs: AGENTS.md, llms.txt and dist-data/routing.json match graph.yaml and the eval set")
def _agent_outputs():
    import export
    agents = read("AGENTS.md")
    for name in dirs:
        if name != gtas.ROUTER and f"[`{name}`](skills/{name}/SKILL.md)" not in agents:
            fail("agents", f"AGENTS.md has no row for {name}")
    for st in graph["router_steps"]:
        if st["title"].lower() not in agents:
            fail("agents", f"AGENTS.md is missing router step {st['id']}")
    for need in ("Load the router first", "Not-for hit", "No match", "Verify outputs", "Don't invent", "Cite the skill"):
        if need not in agents:
            fail("agents", f"AGENTS.md protocol is missing '{need}'")
    for link_name in ("[AGENTS.md](../../AGENTS.md)",):
        if link_name not in read(f"skills/{gtas.ROUTER}/SKILL.md"):
            fail("agents", "the router must link AGENTS.md")
    if "(AGENTS.md)" not in read("README.md"):
        fail("agents", "README must link AGENTS.md")

    # llms.txt, per llmstxt.org: H1 first, then a blockquote, no other H1, H2 sections of link lists.
    lines = read("llms.txt").lstrip("\ufeff").splitlines()
    if not lines or not lines[0].startswith("# "):
        fail("llms", "llms.txt must start with an H1")
    first_block = next((ln for ln in lines[1:] if ln.strip()), "")
    if not first_block.startswith("> "):
        fail("llms", "llms.txt: the H1 must be followed by a blockquote summary")
    if sum(1 for ln in lines if ln.startswith("# ")) != 1:
        fail("llms", "llms.txt must have exactly one H1")
    section, counts = None, {}
    for ln in lines:
        if ln.startswith("- [") and section:
            counts[section] += 1
        if ln.startswith("## "):
            section = ln[3:]
            counts[section] = 0
        elif section and ln.strip() and not re.match(r"^- \[[^\]]+\]\([^)\s]+\)(: .+)?$", ln):
            fail("llms", f"llms.txt: lines under '## {section}' must be '- [name](url): notes', got: {ln[:60]}")
    for sec, n in counts.items():
        if not n:
            fail("llms", f"llms.txt: section '## {sec}' has no links")
    for target in re.findall(r"\]\(([^)\s]+)\)", "\n".join(lines)):
        if not re.match(r"^https?:", target) and not os.path.exists(os.path.join(gtas.ROOT, target)):
            fail("llms", f"llms.txt: broken link {target}")
    listed = set(re.findall(r"\(skills/([a-z0-9-]+)/SKILL\.md\)", "\n".join(lines)))
    if listed != set(dirs):
        fail("llms", f"llms.txt must list every skill; missing {sorted(set(dirs) - listed)}")

    # routing.json: parses, has every skill, and its eval block matches evals/ exactly.
    import json
    try:
        data = json.loads(read(export.ROUTING_JSON))
    except ValueError as exc:
        fail("routing.json", f"does not parse: {exc}")
        return
    for key in ("schema_version", "router", "edge_types", "artifacts", "skills", "examples", "eval"):
        if key not in data:
            fail("routing.json", f"missing key {key}")
    if {s["name"] for s in data.get("skills", [])} != set(dirs):
        fail("routing.json", "skills[] must hold exactly the skill folders")
    for s in data.get("skills", []):
        for k in ("trigger", "not_for", "inputs", "outputs", "edges", "calls"):
            if k not in s:
                fail("routing.json", f"{s.get('name')}: missing {k}")
        if s["name"] != gtas.ROUTER and not s.get("not_for"):
            fail("routing.json", f"{s['name']}: empty not_for")
    cases = export.eval_cases()
    results = export.load_results()
    if results["prompt_set_sha256"] != export.prompt_set_hash(cases):
        fail("routing.json", "evals/results.json was recorded on a different prompt set; re-run the eval and re-record")
    ids = [c["id"] for c in cases]
    for ref, r in results["refs"].items():
        nums = [run["run"] for run in r["runs"]]
        if len(set(nums)) < 3 or len(set(nums)) != len(nums):
            fail("routing.json", f"evals/results.json: {ref} needs 3+ runs with unique run numbers, has {nums}")
        for run in r["runs"]:
            if sorted(run["picks"]) != sorted(ids):
                fail("routing.json", f"evals/results.json: {ref} run {run['run']} doesn't cover every case")
            bad = {p for p in run["picks"].values() if p is not None and p != "none" and p not in skills}
            if bad:
                fail("routing.json", f"evals/results.json: {ref} run {run['run']} has unknown picks {sorted(bad)}")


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
