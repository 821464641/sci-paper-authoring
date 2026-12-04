#!/usr/bin/env bash
# Install sci-paper-authoring into the DeepSeek Harness skills directory.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${1:-$HOME/.dsh/skills/sci-paper-authoring}"

mkdir -p "$DEST"

if command -v rsync >/dev/null 2>&1; then
  rsync -a --exclude '.git' --exclude '__pycache__' --exclude 'reports' "$SRC"/ "$DEST"/
else
  cp -R "$SRC"/. "$DEST"/
  rm -rf "$DEST/.git" "$DEST/__pycache__"
fi

echo "installed -> $DEST"
echo "verify  : ls \"$DEST/SKILL.md\""
echo "test    : python \"$DEST/tests/run_tests.py\""
