#!/usr/bin/env bash
# Build the release archive from dist/ and stamp it with VERSION.
#
# The archive is written to .release/ (gitignored) rather than into dist/, so
# zipping never picks up a previous archive and `git status` stays clean.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
THEME="$(python3 -c "import json;print(json.load(open('palette.json'))['name'])")"
VERSION="$(cat VERSION)"
mkdir -p .release
OUT="$ROOT/.release/$THEME-$VERSION.zip"

rm -f "$OUT"
( cd dist && zip -qr "$OUT" . -x '*.vsix' )
echo "built $OUT"
