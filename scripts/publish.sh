#!/usr/bin/env bash
# Publish the packaged VSIX to the VS Code Marketplace and Open VSX.
#
# Tokens are read from the environment:
#   VSCE_PAT  Azure DevOps PAT with Marketplace > Manage scope
#   OVSX_PAT  open-vsx.org access token
#
# Each registry is skipped when its token is absent, so you can publish to one
# without the other. At least one must be set.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SLUG="$(python3 -c "import json;print(json.load(open('palette.json'))['name'].lower())")"
VERSION="$(cat VERSION)"
VSIX="$ROOT/dist/vscode/$SLUG-theme/$SLUG-theme-$VERSION.vsix"

if [[ ! -f "$VSIX" ]]; then
  echo "missing $VSIX; building it"
  make vsix
fi

published=0

if [[ -n "${VSCE_PAT:-}" ]]; then
  echo "Publishing to the VS Code Marketplace..."
  npx --yes @vscode/vsce publish --packagePath "$VSIX" --pat "$VSCE_PAT"
  published=1
else
  echo "VSCE_PAT is not set; skipping the VS Code Marketplace."
fi

if [[ -n "${OVSX_PAT:-}" ]]; then
  echo "Publishing to Open VSX..."
  npx --yes ovsx publish "$VSIX" --pat "$OVSX_PAT"
  published=1
else
  echo "OVSX_PAT is not set; skipping Open VSX."
fi

if [[ "$published" -eq 0 ]]; then
  echo "Nothing published. Set VSCE_PAT and/or OVSX_PAT." >&2
  exit 1
fi
