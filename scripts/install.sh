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
  [[ -f "$DIST/ghostty/polaris-light" ]] && cp "$DIST/ghostty/polaris-light" "$dir/themes/polaris-light"
  say "installed $dir/themes/polaris (and polaris-light)"

  # macOS Ghostty reads App Support, not the XDG path. Prefer whichever config
  # already exists there so we never theme a file Ghostty ignores.
  local cfg="$dir/config"
  local mac_cfg="$HOME/Library/Application Support/com.mitchellh.ghostty/config.ghostty"
  if [[ "$(uname -s)" == "Darwin" && -e "$mac_cfg" ]]; then
    cfg="$mac_cfg"
  fi
  say "editing $cfg"
  backup "$cfg"
  if grep -qE '^\s*theme\s*=\s*polaris\s*$' "$cfg" 2>/dev/null; then
    say "$cfg already uses polaris"
  elif grep -qE '^\s*theme\s*=' "$cfg" 2>/dev/null; then
    # Replace the existing theme line rather than adding a second one.
    local old
    old="$(grep -m1 -E '^\s*theme\s*=' "$cfg")"
    python3 - "$cfg" <<'PY'
import re, sys
path = sys.argv[1]
text = open(path).read()
text = re.sub(r'^[ \t]*theme[ \t]*=[ \t]*.*$', 'theme = polaris', text, count=1, flags=re.M)
open(path, 'w').write(text)
PY
    say "replaced '$old' with 'theme = polaris' in $cfg"
  else
    ensure_block "$cfg" "polaris" "theme = polaris"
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

install_gitui() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/gitui"
  mkdir -p "$dir"
  backup "$dir/theme.ron"
  cp "$DIST/gitui/polaris.ron" "$dir/theme.ron"
  say "installed $dir/theme.ron (gitui loads theme.ron from its config dir)"
}

install_jj() {
  local cfg="${XDG_CONFIG_HOME:-$HOME/.config}/jj/config.toml"
  mkdir -p "$(dirname "$cfg")"
  touch "$cfg"
  backup "$cfg"
  # Replace an existing polaris block, or append one. jj errors outright on a
  # duplicate [colors] key, so this must never stack blocks.
  python3 - "$cfg" "$DIST/jj/polaris-colors.toml" <<'PY'
import re, sys
cfg_path, theme_path = sys.argv[1], sys.argv[2]
body = open(theme_path).read().split("[colors]", 1)[1].strip("\n")
block = "# >>> polaris >>>\n[colors]\n" + body + "\n# <<< polaris <<<\n"
text = open(cfg_path).read()
pattern = re.compile(r"^# >>> polaris >>>.*?^# <<< polaris <<<\n?", re.M | re.S)
if pattern.search(text):
    text = pattern.sub(block, text)
else:
    text = text.rstrip("\n") + "\n\n" + block
open(cfg_path, "w").write(text)
PY
  say "updated $cfg"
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
    gitui) install_gitui ;;
    jj) install_jj ;;
    all)
      install_ghostty; install_omp; install_jcode; install_starship
      install_nvim; install_fzf; install_btop; install_gitui; install_jj ;;
    *) echo "unknown target: $target" >&2; exit 2 ;;
  esac
done
echo "Done."
