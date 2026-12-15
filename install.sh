#!/bin/sh
# Install game-tech-agent-skills into Claude Code, Codex or Cursor skill folders.
# Run it from a clone of the repo (it never downloads anything):
#   git clone --depth 1 --branch v1.1.0 https://github.com/autoGameFactory-by-Gameselo-com/masterful-game-studio && ./masterful-game-studio/install.sh
#   ./install.sh --help
# No sudo, no telemetry, no network at all. Re-running updates in place.
set -eu

REPO_SLUG="autoGameFactory-by-Gameselo-com/masterful-game-studio"
MARKER=".game-tech-agent-skills-installed"
TARGET=auto SCOPE=user SKILLS="*" DRY_RUN=0 UNINSTALL=0
NL='
'

usage() {
  cat <<'HELP'
Usage: ./install.sh [options]   (run from a clone of the repo)
  --target <host|dir>  claude | codex | cursor | agents | auto | /absolute/dir  (default: auto)
                       auto installs for every agent it detects on this machine
  --project            install into ./.<host>/skills instead of ~/.<host>/skills
  --user               install into the home directory (default)
  --skills <a,b,...>   only these skills (the router is always added); default: all
  --dry-run            print what would change and change nothing
  --uninstall          remove only skill folders this script installed
HELP
}

die() { printf 'install.sh: %s\n' "$*" >&2; exit 1; }

while [ $# -gt 0 ]; do
  case "$1" in
    --target) TARGET="${2:?--target needs a value}"; shift 2 ;;
    --project) SCOPE=project; shift ;;
    --user) SCOPE=user; shift ;;
    --skills|--only) SKILLS="${2:?--skills needs a value}"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) die "unknown option: $1 (see --help)" ;;
  esac
done
case "$TARGET" in
  auto|claude|codex|cursor|agents|/*) ;;
  *) die "--target must be claude, codex, cursor, agents, auto or an absolute path" ;;
esac

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")" 2>/dev/null && pwd) || die "cannot find the folder this script is in"
[ "$UNINSTALL" = 1 ] || [ -d "$ROOT/skills/game-tech-router" ] || die "run this from a clone of the repo: git clone --depth 1 <repo-url> && ./<folder>/install.sh"

has() { command -v "$1" >/dev/null 2>&1 || [ -d "$HOME/.$2" ]; }

dest_dirs() {
  if [ "$SCOPE" = user ]; then base=${HOME:?HOME is not set}; else base=$(pwd); fi
  case "$TARGET" in
    /*) echo "$TARGET" ;;
    claude) echo "$base/.claude/skills" ;;
    codex|agents) echo "$base/.agents/skills" ;;
    cursor) echo "$base/.cursor/skills" ;;
    auto)
      picked=""
      if has claude claude; then echo "$base/.claude/skills"; picked=1; fi
      if has codex codex; then echo "$base/.agents/skills"; picked=1; fi
      # Cursor also reads .claude/skills and .agents/skills, so .cursor/skills only when it's alone.
      if [ -z "$picked" ] && { has cursor cursor || has cursor-agent cursor; }; then
        echo "$base/.cursor/skills"; picked=1
      fi
      [ -n "$picked" ] || printf '%s\n%s\n' "$base/.claude/skills" "$base/.agents/skills"
      ;;
  esac
}

list_skills() {
  if [ "$SKILLS" = "*" ]; then
    for f in "$ROOT"/skills/*/SKILL.md; do basename "$(dirname "$f")"; done
  else
    printf '%s\ngame-tech-router\n' "$SKILLS" | tr ',' '\n'
  fi | awk 'NF && !seen[$0]++'
}

say() { if [ "$DRY_RUN" = 1 ]; then printf 'would %s\n' "$*"; else printf '%s\n' "$*"; fi; }

IFS=$NL
if [ "$UNINSTALL" = 1 ]; then
  removed=0
  for dest in $(dest_dirs); do
    for f in "$dest"/*/"$MARKER"; do
      [ -f "$f" ] || continue
      dir=$(dirname "$f"); [ ! -L "$dir" ] || continue
      say "remove $dir"
      [ "$DRY_RUN" = 1 ] || rm -rf "$dir"
      removed=$((removed + 1))
    done
  done
  [ "$removed" -gt 0 ] || echo "Nothing to remove: no folders installed by this script under the chosen targets."
  exit 0
fi

skills=$(list_skills)
for name in $skills; do
  case "$name" in *[!a-z0-9-]*|-*) die "invalid skill name: $name" ;; esac
  [ -f "$ROOT/skills/$name/SKILL.md" ] || die "unknown skill: $name"
done
count=0
for dest in $(dest_dirs); do
  [ "$DRY_RUN" = 1 ] || mkdir -p "$dest"
  for name in $skills; do
    out="$dest/$name"
    if { [ -e "$out" ] || [ -L "$out" ]; } && { [ -L "$out" ] || [ ! -f "$out/$MARKER" ]; }; then
      printf 'skipped %s: it exists and was not installed by this script\n' "$out" >&2
      continue
    fi
    if [ -d "$out" ]; then verb=update; else verb=install; fi
    say "$verb $name -> $out"
    if [ "$DRY_RUN" = 0 ]; then
      rm -rf "$out.tmp.$$"
      cp -R "$ROOT/skills/$name" "$out.tmp.$$"
      echo "Installed by install.sh from $REPO_SLUG. Safe to delete with --uninstall." > "$out.tmp.$$/$MARKER"
      if [ -d "$out" ]; then mv "$out" "$out.old.$$"; fi
      if mv "$out.tmp.$$" "$out"; then rm -rf "$out.old.$$"
      else [ ! -d "$out.old.$$" ] || mv "$out.old.$$" "$out"; die "could not move $name into place"; fi
    fi
    count=$((count + 1))
  done
done
say "set up $count skill folder(s). In your agent, load game-tech-router first."
