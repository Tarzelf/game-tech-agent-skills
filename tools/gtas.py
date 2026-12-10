"""Shared helpers for the pack's tools: a strict YAML-subset loader and skill I/O.

Standard library only. The loader accepts the subset used by graph.yaml and
evals/routing.yaml: block mappings, block sequences, plain or double-quoted
scalars, and flow lists of plain scalars ([a, b]). Anything else raises.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(ROOT, "skills")
ROUTER = "game-tech-router"


class YamlError(ValueError):
    pass


def _scalar(text, where):
    text = text.strip()
    if text.startswith('"'):
        if not text.endswith('"') or len(text) < 2:
            raise YamlError(f"{where}: unterminated quoted string")
        return json.loads(text)
    if text.startswith("'"):
        raise YamlError(f"{where}: use double quotes, not single quotes")
    if text.startswith("["):
        if not text.endswith("]"):
            raise YamlError(f"{where}: unterminated flow list")
        inner = text[1:-1].strip()
        if not inner:
            return []
        return [_scalar(x, where) for x in inner.split(",")]
    if text.startswith(("{", "&", "*", "!", "|", ">")):
        raise YamlError(f"{where}: unsupported YAML syntax {text[:1]!r}")
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    return text


def _strip_comment(line):
    out, quoted = [], False
    for i, ch in enumerate(line):
        if ch == '"' and (i == 0 or line[i - 1] != "\\"):
            quoted = not quoted
        if ch == "#" and not quoted and (i == 0 or line[i - 1] in " \t"):
            break
        out.append(ch)
    return "".join(out).rstrip()


def load_yaml(path):
    lines = []
    with open(path, encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            if "\t" in raw[: len(raw) - len(raw.lstrip())]:
                raise YamlError(f"{path}:{n}: tabs are not allowed for indentation")
            line = _strip_comment(raw.rstrip("\n"))
            if line.strip():
                lines.append((n, len(line) - len(line.lstrip(" ")), line.strip()))
    value, pos = _block(lines, 0, 0, path)
    if pos != len(lines):
        n = lines[pos][0]
        raise YamlError(f"{path}:{n}: unexpected indentation")
    return value


def _split_key(text, where):
    m = re.match(r'^([A-Za-z0-9_.\-]+):(?:\s+(.*))?$', text)
    if not m:
        raise YamlError(f"{where}: expected 'key: value', got {text!r}")
    return m.group(1), m.group(2)


def _block(lines, pos, indent, path):
    if pos >= len(lines):
        return None, pos
    n, ind, text = lines[pos]
    if ind != indent:
        raise YamlError(f"{path}:{n}: expected indent {indent}, got {ind}")
    if text.startswith("- ") or text == "-":
        return _seq(lines, pos, indent, path)
    return _map(lines, pos, indent, path)


def _map(lines, pos, indent, path, first=None):
    result = {}
    while pos < len(lines):
        n, ind, text = lines[pos]
        if first is not None:
            text, ind, first = first, indent, None
        if ind < indent:
            break
        if ind > indent:
            raise YamlError(f"{path}:{n}: unexpected indentation")
        if text.startswith("- "):
            break
        key, rest = _split_key(text, f"{path}:{n}")
        if key in result:
            raise YamlError(f"{path}:{n}: duplicate key {key!r}")
        pos += 1
        if rest is None or rest == "":
            if pos < len(lines) and lines[pos][1] > indent:
                result[key], pos = _block(lines, pos, lines[pos][1], path)
            elif pos < len(lines) and lines[pos][1] == indent and lines[pos][2].startswith("- "):
                result[key], pos = _seq(lines, pos, indent, path)
            else:
                result[key] = None
        else:
            result[key] = _scalar(rest, f"{path}:{n}")
    return result, pos


def _seq(lines, pos, indent, path):
    result = []
    while pos < len(lines):
        n, ind, text = lines[pos]
        if ind != indent or not (text.startswith("- ") or text == "-"):
            break
        item = text[1:].strip()
        if not item:
            pos += 1
            value, pos = _block(lines, pos, lines[pos][1], path)
            result.append(value)
            continue
        if re.match(r'^[A-Za-z0-9_.\-]+:(\s|$)', item) and not item.startswith('"'):
            child = indent + 2
            lines[pos] = (n, child, item)
            value, pos = _map(lines, pos, child, path)
            result.append(value)
        else:
            result.append(_scalar(item, f"{path}:{n}"))
            pos += 1
    return result, pos


def load_graph():
    return load_yaml(os.path.join(ROOT, "graph.yaml"))


FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def read_skill(name):
    path = os.path.join(SKILLS_DIR, name, "SKILL.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = FRONT.match(text)
    if not m:
        raise ValueError(f"{path}: missing YAML frontmatter")
    meta = {}
    for line in m.group(1).splitlines():
        key, _, val = line.partition(":")
        meta[key.strip()] = val.strip()
    return path, text, meta


def skill_dirs():
    return sorted(d for d in os.listdir(SKILLS_DIR)
                  if os.path.isfile(os.path.join(SKILLS_DIR, d, "SKILL.md")))
