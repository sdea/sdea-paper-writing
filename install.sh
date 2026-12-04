#!/usr/bin/env bash
# install.sh - install or update the sdea-paper-writing skill for Claude Code.
#
# Usage:
#   ./install.sh                 install to ~/.claude/skills/sdea-paper-writing
#   ./install.sh --name NAME     install under another name (if "sdea-paper-writing" is taken)
#   ./install.sh --force         replace a different skill that already uses the name
#
# Updating (git pull, then ./install.sh) replaces the skill files but keeps your own:
#   references/author-style.md   (once built)
#   references/exemplars/*.md    (except the shipped README.md)
#   references/venues/*.md       (venue files you added)
#   learned-rules or edits you made to those files
# Anything else you edited inside the installed skill is overwritten; a backup of the
# previous installation is kept next to it as <name>.bak.

set -eu

BASE="sdea-paper-writing"
NAME="$BASE"
FORCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --name) NAME="${2:?--name needs a value}"; shift 2 ;;
    --force) FORCE=1; shift ;;
    -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
done

REPO="$(cd "$(dirname "$0")" && pwd)"
SRC="$REPO/skill"
DEST="$HOME/.claude/skills/$NAME"
MARKER=".installed-from-sdea-paper-writing-repo"

[ -f "$SRC/SKILL.md" ] || { echo "ERROR: $SRC/SKILL.md not found; run this from the repository." >&2; exit 1; }

# A skill with the same name that this script did not install: stop unless --force.
if [ -d "$DEST" ] && [ ! -f "$DEST/$MARKER" ] && [ "$FORCE" -ne 1 ]; then
  echo "A different skill is already installed at $DEST:"
  grep -m1 '^description:' "$DEST/SKILL.md" 2>/dev/null | cut -c1-160 || true
  echo
  echo "Options:"
  echo "  ./install.sh --name my-paper-writing        # install this one under another name"
  echo "  ./install.sh --force                        # replace it (a backup is kept as $NAME.bak)"
  exit 1
fi

# Keep the user's own files from an earlier installation.
KEEP="$(mktemp -d)"
trap 'rm -rf "$KEEP"' EXIT
if [ -d "$DEST" ]; then
  ref="$DEST/references"
  if [ -f "$ref/author-style.md" ] && ! grep -q 'Status: NOT BUILT' "$ref/author-style.md"; then
    cp "$ref/author-style.md" "$KEEP/author-style.md"
  fi
  mkdir -p "$KEEP/exemplars" "$KEEP/venues"
  for f in "$ref"/exemplars/*.md; do
    [ -f "$f" ] && [ "$(basename "$f")" != "README.md" ] && cp "$f" "$KEEP/exemplars/"
  done
  for f in "$ref"/venues/*.md; do
    [ -f "$f" ] && [ ! -f "$SRC/references/venues/$(basename "$f")" ] && cp "$f" "$KEEP/venues/"
  done
  rm -rf "$DEST.bak"
  mv "$DEST" "$DEST.bak"
fi

mkdir -p "$(dirname "$DEST")"
cp -R "$SRC" "$DEST"
chmod +x "$DEST"/scripts/*.sh "$DEST"/scripts/*.py 2>/dev/null || true

# If installed under another name, keep the skill's name in step with its folder.
if [ "$NAME" != "$BASE" ]; then
  sed -i.orig "s/^name: $BASE$/name: $NAME/" "$DEST/SKILL.md" && rm -f "$DEST/SKILL.md.orig"
fi

restored=""
if [ -f "$KEEP/author-style.md" ]; then
  cp "$KEEP/author-style.md" "$DEST/references/author-style.md"; restored="$restored author-style.md"
fi
for f in "$KEEP"/exemplars/*.md; do
  [ -f "$f" ] && cp "$f" "$DEST/references/exemplars/" && restored="$restored exemplars/$(basename "$f")"
done
for f in "$KEEP"/venues/*.md; do
  [ -f "$f" ] && cp "$f" "$DEST/references/venues/" && restored="$restored venues/$(basename "$f")"
done

printf 'repo: %s\ncommit: %s\ninstalled: %s\n' "$REPO" \
  "$(git -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo unknown)" "$(date '+%Y-%m-%d %H:%M')" > "$DEST/$MARKER"

echo "Installed the skill to $DEST"
[ -n "$restored" ] && echo "Kept your files:$restored"
[ -d "$DEST.bak" ] && echo "Previous installation backed up to $DEST.bak"
if grep -q 'Status: NOT BUILT' "$DEST/references/author-style.md"; then
  echo
  echo "Your style profile is not built yet. In Claude Code, ask for 'learn-style' on a folder"
  echo "of your papers (see HANDOVER.md, step 3)."
fi
echo
echo "Start a new Claude Code session to load it, then type /$NAME or just ask for help with a paper."
