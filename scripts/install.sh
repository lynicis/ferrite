#!/usr/bin/env bash
# Install the Polaris palette into one or more tools.
#
#   ./scripts/install.sh ghostty
#   ./scripts/install.sh all
#
# Every file it overwrites is backed up next to itself with a
# `.polaris-backup-<timestamp>` suffix.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST="$ROOT/dist"
STAMP="$(date +%Y%m%d-%H%M%S)"

say() { printf '  %s\n' "$*"; }

backup() {
  local file="$1"
  if [[ -e "$file" && ! -e "$file.polaris-backup-$STAMP" ]]; then
    cp -p "$file" "$file.polaris-backup-$STAMP"
    say "backed up $file -> $file.polaris-backup-$STAMP"
  fi
}

ensure_block() {
  # Append a marked block to a file once; idempotent.
  local file="$1" marker="$2" block="$3"
  touch "$file"
  if grep -q "$marker" "$file"; then
    say "$file already contains $marker"
    return
  fi
  printf '\n# >>> polaris >>>\n%s\n# <<< polaris <<<\n' "$block" >> "$file"
  say "added polaris block to $file"
}

install_ghostty() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/ghostty"
  mkdir -p "$dir/themes"
  cp "$DIST/ghostty/polaris" "$dir/themes/polaris"
  say "installed $dir/themes/polaris"
  backup "$dir/config"
  if grep -qE '^\s*theme\s*=' "$dir/config" 2>/dev/null; then
    say "NOTE: $dir/config already sets a theme; leaving it. Set it to 'polaris' to use Polaris."
  else
    ensure_block "$dir/config" "polaris" "theme = polaris"
  fi
  say "Ghostty: reload with cmd+shift+, or restart terminal"
}

install_omp() {
  local dir="${OMP_AGENT_DIR:-$HOME/.omp/agent}"
  mkdir -p "$dir/themes"
  cp "$DIST/omp/polaris.json" "$dir/themes/polaris.json"
  say "installed $dir/themes/polaris.json"
  # Apply the jcode-style status line: plain right-aligned row, no borders.
  local omp_bin
  if [[ -x "$HOME/.bun/bin/omp" ]]; then
    omp_bin="$HOME/.bun/bin/omp"
  else
    omp_bin="$(command -v omp || true)"
  fi
  if [[ -n "$omp_bin" ]]; then
    python3 - "$DIST/omp/statusline.json" "$omp_bin" <<'PY'
import json, subprocess, sys
settings, omp = sys.argv[1], sys.argv[2]
for key, value in json.load(open(settings)).items():
    arg = json.dumps(value) if isinstance(value, (list, bool)) else str(value)
    subprocess.run([omp, "config", "set", key, arg], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
PY
    say "applied jcode-style status line via omp config"
  else
    say "omp not found; apply $DIST/omp/statusline.json with 'omp config set'"
  fi
}

install_jcode() {
  local cfg="${JCODE_CONFIG:-$HOME/.jcode/config.toml}"
  backup "$cfg"
  python3 - "$cfg" "$DIST/jcode/polaris.toml" <<'PY'
import re, sys
cfg_path, theme_path = sys.argv[1], sys.argv[2]
theme = {}
for line in open(theme_path):
    m = re.match(r'^\s*([a-z_]+)\s*=\s*"([^"]+)"', line)
    if m:
        theme[m.group(1)] = m.group(2)
text = open(cfg_path).read()
block = "[display.colors]\n" + "".join(f'{k} = "{v}"\n' for k, v in theme.items())
if re.search(r'^\[display\.colors\]', text, re.M):
    # Replace an existing table, stopping at the next [table].
    text = re.sub(r'^\[display\.colors\].*?(?=^\[|\Z)', block, text, flags=re.M | re.S)
else:
    text = text.rstrip() + "\n\n" + block
open(cfg_path, "w").write(text)
PY
  say "updated $cfg"
}

install_starship() {
  local cfg="${XDG_CONFIG_HOME:-$HOME/.config}/starship.toml"
  backup "$cfg"
  cp "$DIST/starship/starship.toml" "$cfg"
  say "installed $cfg"
}

install_nvim() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/nvim"
  mkdir -p "$dir/colors" "$dir/lua/plugins"
  cp "$DIST/nvim/colors/polaris.lua" "$dir/colors/polaris.lua"
  say "installed $dir/colors/polaris.lua"
  local spec="$dir/lua/plugins/polaris.lua"
  if [[ ! -e "$spec" ]]; then
    cat > "$spec" <<'LUA'
-- Polaris colorscheme (installed by polaris/scripts/install.sh)
return {
  { "LazyVim/LazyVim", opts = { colorscheme = "polaris" } },
}
LUA
    say "installed $spec (LazyVim picks up Polaris)"
  else
    say "$spec exists; leaving it (set colorscheme = \"polaris\" manually)"
  fi
}

install_fzf() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/polaris"
  mkdir -p "$dir"
  local opts
  opts="$(paste -sd' ' "$DIST/fzf/polaris.sh")"
  {
    echo "# Polaris fzf colors (generated)"
    printf 'export FZF_DEFAULT_OPTS="$FZF_DEFAULT_OPTS %s"\n' "$opts"
  } > "$dir/fzf.sh"
  say "installed $dir/fzf.sh"
  local rc="${ZDOTDIR:-$HOME}/.zshrc"
  backup "$rc"
  ensure_block "$rc" "polaris/fzf.sh" '[[ -f "$HOME/.config/polaris/fzf.sh" ]] && source "$HOME/.config/polaris/fzf.sh"'
}

install_btop() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/btop/themes"
  mkdir -p "$dir"
  cp "$DIST/btop/polaris.theme" "$dir/polaris.theme"
  say "installed $dir/polaris.theme"
  say "Enable with: color_theme = \"polaris\" in btop.conf"
}

targets="${*:-all}"
for target in $targets; do
  case "$target" in
    ghostty) install_ghostty ;;
    omp) install_omp ;;
    jcode) install_jcode ;;
    starship) install_starship ;;
    nvim) install_nvim ;;
    fzf) install_fzf ;;
    btop) install_btop ;;
    all)
      install_ghostty; install_omp; install_jcode; install_starship
      install_nvim; install_fzf; install_btop ;;
    *) echo "unknown target: $target" >&2; exit 2 ;;
  esac
done
echo "Done."
