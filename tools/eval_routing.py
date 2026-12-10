#!/usr/bin/env python3
"""Routing eval: can an agent pick the right first skill from the router and descriptions alone?

For each case in evals/routing.yaml, the script builds a prompt that holds only
the router's SKILL.md and every skill's name + description (read from a git ref,
so you can score an older version), pipes it to a model CLI, and scores the
"first" skill in the JSON reply.

  python3 tools/eval_routing.py --ref HEAD --cmd "claude -p" --out results.json
  python3 tools/eval_routing.py --ref origin/main --cmd "codex exec --skip-git-repo-check -"

The command runs in an empty temporary directory so the model can't read the
repo (and the expected answers). It costs one model call per case. Standard
library only.
"""
import argparse
import concurrent.futures
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gtas  # noqa: E402

INSTRUCTIONS = """You are a coding agent choosing which skill to load for a game-dev task.
You can see only the skill list below (name and description) and the router skill, which is already loaded.
Pick the FIRST skill to load for the task (not the router). If the engine already provides the feature
and no skill should be loaded, answer "none". Then list the skills you expect to use in order.
Reply with ONLY one line of JSON: {"first": "<skill name or none>", "chain": ["<skill>", ...]}"""


def git_show(ref, path):
    return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=gtas.ROOT, check=True,
                          capture_output=True, text=True).stdout


def load_pack(ref):
    names = subprocess.run(["git", "ls-tree", "--name-only", f"{ref}:skills"], cwd=gtas.ROOT,
                           check=True, capture_output=True, text=True).stdout.split()
    skills, router = [], ""
    for n in names:
        text = git_show(ref, f"skills/{n}/SKILL.md")
        desc = re.search(r"^description: (.*)$", text, re.M).group(1).strip()
        skills.append((n, desc))
        if n == gtas.ROUTER:
            router = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    return skills, router


def build_prompt(skills, router, task):
    listing = "\n".join(f"- {n}: {d}" for n, d in skills)
    return (f"{INSTRUCTIONS}\n\n## Skills\n{listing}\n\n## Router skill (loaded)\n{router}\n\n"
            f"## Task\n{task}\n")


def parse_reply(text):
    for m in reversed(list(re.finditer(r"\{[^{}]*\"first\"[^{}]*\}", text, re.S))):
        try:
            return json.loads(m.group(0))
        except json.JSONDecodeError:
            continue
    return {"first": None, "chain": [], "error": "no JSON reply"}


def run_case(cmd, prompt, timeout):
    with tempfile.TemporaryDirectory() as empty:
        proc = subprocess.run(shlex.split(cmd), input=prompt, capture_output=True, text=True,
                              cwd=empty, timeout=timeout)
    return parse_reply(proc.stdout), proc.returncode


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", default="HEAD", help="git ref whose skills to score (default HEAD)")
    ap.add_argument("--cmd", required=False, help="model CLI that reads the prompt on stdin")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--out", help="write per-case results as JSON")
    ap.add_argument("--print-prompt", metavar="CASE_ID", help="print one case's prompt and exit")
    ap.add_argument("--guide-ref", help="also put AGENTS.md and docs/agent-guide.md from this git ref in the prompt")
    ap.add_argument("--subset", choices=["all", "routing", "error-start"], default="all",
                    help="which cases to run (default all)")
    args = ap.parse_args()

    cases = gtas.load_yaml(os.path.join(gtas.ROOT, "evals", "routing.yaml"))["cases"]
    if args.subset != "all":
        cases = [c for c in cases if c.get("subset", "routing") == args.subset]
    skills, router = load_pack(args.ref)
    guide = ""
    if args.guide_ref:
        for path in ("AGENTS.md", "docs/agent-guide.md"):
            if args.guide_ref == "WORKTREE":
                with open(os.path.join(gtas.ROOT, path), encoding="utf-8") as fh:
                    guide += f"\n\n## Guide: {path}\n" + fh.read()
            else:
                guide += f"\n\n## Guide: {path}\n" + git_show(args.guide_ref, path)
    if args.print_prompt:
        case = next(c for c in cases if c["id"] == args.print_prompt)
        print(build_prompt(skills, router, case["prompt"]) + guide)
        return 0
    if not args.cmd:
        ap.error("--cmd is required unless --print-prompt is used")

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(run_case, args.cmd, build_prompt(skills, router, c["prompt"]) + guide, args.timeout): c
                   for c in cases}
        for fut in concurrent.futures.as_completed(futures):
            c = futures[fut]
            try:
                reply, code = fut.result()
            except Exception as exc:  # timeout or CLI failure counts as a miss
                reply, code = {"first": None, "chain": [], "error": str(exc)}, -1
            got = (reply.get("first") or "").strip().lower() or None
            # A CLI that exits nonzero is a miss even if it printed a matching answer.
            results.append({"id": c["id"], "expected": c["first"], "got": got,
                            "ok": code == 0 and got == c["first"],
                            "chain": reply.get("chain"), "near_miss": c.get("near_miss"), "exit": code,
                            "error": reply.get("error")})
    results.sort(key=lambda r: r["id"])
    score = sum(r["ok"] for r in results)
    for r in results:
        print(f"{'PASS' if r['ok'] else 'MISS'}  {r['id']}  expected={r['expected']:<32} got={r['got']}")
    print(f"\nref={args.ref}  first-skill accuracy: {score}/{len(results)}")
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump({"ref": args.ref, "guide_ref": args.guide_ref, "subset": args.subset, "cmd": args.cmd, "score": score, "total": len(results),
                       "results": results}, fh, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
