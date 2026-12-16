#!/usr/bin/env python3
"""Write the README's local count badges as SVG files in assets/badges/.

  python3 tools/badges.py                 rewrite skills.svg and release.svg from graph.yaml
  python3 tools/badges.py --stars N       also rewrite assets/badges/stars.svg with N
  python3 tools/badges.py --check         exit 1 if skills.svg would change

The badges are committed files, so the README never loads an image from a
third-party badge service. .github/workflows/badges.yml refreshes stars.svg.
Standard library only.
"""
import os
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gtas  # noqa: E402

OUT_DIR = os.path.join(gtas.ROOT, "assets", "badges")


def text_width(text):
    return int(len(text) * 6.6) + 12


def svg(label, value, color):
    lw, vw = text_width(label), text_width(value)
    w = lw + vw
    label, value = escape(label), escape(value)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="20" role="img" '
        f'aria-label="{label}: {value}">\n'
        f'  <title>{label}: {value}</title>\n'
        f'  <linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/>'
        f'<stop offset="1" stop-opacity=".1"/></linearGradient>\n'
        f'  <clipPath id="r"><rect width="{w}" height="20" rx="3" fill="#fff"/></clipPath>\n'
        f'  <g clip-path="url(#r)">\n'
        f'    <rect width="{lw}" height="20" fill="#555"/>\n'
        f'    <rect x="{lw}" width="{vw}" height="20" fill="{color}"/>\n'
        f'    <rect width="{w}" height="20" fill="url(#s)"/>\n'
        f'  </g>\n'
        f'  <g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11">\n'
        f'    <text x="{lw / 2}" y="14">{label}</text>\n'
        f'    <text x="{lw + vw / 2}" y="14">{value}</text>\n'
        f'  </g>\n'
        f'</svg>\n'
    )


def skill_count():
    return len(gtas.load_graph()["skills"])


def wanted(argv):
    graph = gtas.load_graph()
    out = {"skills.svg": svg("skills", str(skill_count()), "#2e7d32"),
           "release.svg": svg("release", str(graph["release_tag"]), "#6a1b9a")}
    if "--stars" in argv:
        n = argv[argv.index("--stars") + 1]
        if not n.isdigit():
            raise SystemExit("--stars needs a whole number")
        out["stars.svg"] = svg("stars", n, "#1565c0")
    return out


def main():
    check = "--check" in sys.argv
    changed = []
    for name, body in wanted(sys.argv).items():
        path = os.path.join(OUT_DIR, name)
        old = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                old = fh.read()
        if old != body:
            changed.append(name)
            if not check:
                os.makedirs(OUT_DIR, exist_ok=True)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(body)
    if check:
        stars = os.path.join(OUT_DIR, "stars.svg")
        if not os.path.exists(stars):
            changed.append("stars.svg (missing)")
        if changed:
            print("Badges are out of date. Run: python3 tools/badges.py")
            for c in changed:
                print("  drift:", c)
            return 1
        print("badges are up to date")
        return 0
    print("updated " + ", ".join(changed) if changed else "badges are up to date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
