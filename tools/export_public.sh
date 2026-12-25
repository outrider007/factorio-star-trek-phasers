#!/usr/bin/env bash
# Copies the mod from this (private, full) repo into the public repo outrider007/factorio-star-trek-phasers without private files.
# Usage: tools/export_public.sh "commit message"
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
DST="${FAZERY_PUBLIC_DIR:-$SRC/../factorio-star-trek-phasers-public}"
REMOTE="https://github.com/outrider007/factorio-star-trek-phasers.git"
MSG="${1:-Release $(python3 -c "import json;print(json.load(open('$SRC/info.json'))['version'])")}"
# Private files: never published.
EXCLUDES=(--exclude=./.git --exclude=./dist --exclude=__pycache__ --exclude=./.claude
          --exclude=./CLAUDE.md --exclude=./portal/NAHRANI.md)

if [ ! -d "$DST/.git" ]; then
  git clone "$REMOTE" "$DST" 2>/dev/null || { mkdir -p "$DST"; git -C "$DST" init -b main; git -C "$DST" remote add origin "$REMOTE"; }
fi
git -C "$DST" config user.name "outrider007"
git -C "$DST" config user.email "84149969+outrider007@users.noreply.github.com"

# Guard: only ever wipe a clone of the public repo, never this project.
DST="$(cd "$DST" && pwd)"
[ "$DST" != "$SRC" ] || { echo "ABORT: target is the source repo" >&2; exit 1; }
[ "$(git -C "$DST" remote get-url origin)" = "$REMOTE" ] || { echo "ABORT: $DST is not a clone of $REMOTE" >&2; exit 1; }
# Mirror: wipe the public tree (except .git), then copy the allowed files.
find "$DST" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
tar -C "$SRC" "${EXCLUDES[@]}" -cf - . | tar -C "$DST" -xf -

# Safety net: refuse to publish anything that looks private. The patterns live OUTSIDE the repo
# (one extended regex per line), so they are never published themselves.
PATTERNS="${FAZERY_PRIVATE_PATTERNS:-$HOME/.config/fazery/private-patterns}"
[ -s "$PATTERNS" ] || { echo "ABORT: missing $PATTERNS" >&2; exit 1; }
if grep -rIilE -f "$PATTERNS" --exclude-dir=.git "$DST"; then
  echo "ABORT: private data found in the files above" >&2; exit 1
fi
[ -e "$DST/CLAUDE.md" ] && { echo "ABORT: CLAUDE.md in public tree" >&2; exit 1; }

git -C "$DST" add -A
if git -C "$DST" diff --cached --quiet; then echo "Nothing to publish."; exit 0; fi
git -C "$DST" commit -q -m "$MSG"
git -C "$DST" push -u origin main
