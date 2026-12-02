#!/usr/bin/env bash
# Install the theme in dist/ into one or more tools.
#
#   ./scripts/install.sh ghostty
#   ./scripts/install.sh all
#
# The theme name and slug come from palette.json, so renaming the palette
# renames every artifact without touching this script.
#
# Every file it overwrites is backed up next to itself with a
# `.<theme>-backup-<timestamp>` suffix.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST="$ROOT/dist"
STAMP="$(date +%Y%m%d-%H%M%S)"

THEME="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['name'])" "$ROOT/palette.json")"
TITLE="$(python3 -c "import sys;print(sys.argv[1][0].upper()+sys.argv[1][1:])" "$THEME")"

say() { printf '  %s\n' "$*"; }

backup() {
  local file="$1"
  if [[ -e "$file" && ! -e "$file.$THEME-backup-$STAMP" ]]; then
    cp -p "$file" "$file.$THEME-backup-$STAMP"
    say "backed up $file"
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
  printf '\n# >>> %s >>>\n%s\n# <<< %s <<<\n' "$THEME" "$block" "$THEME" >> "$file"
  say "added $THEME block to $file"
}

install_ghostty() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/ghostty"
  mkdir -p "$dir/themes"
  cp "$DIST/ghostty/$THEME" "$dir/themes/$THEME"
  [[ -f "$DIST/ghostty/$THEME-light" ]] && cp "$DIST/ghostty/$THEME-light" "$dir/themes/$THEME-light"
  say "installed $dir/themes/$THEME (and $THEME-light)"

  # macOS Ghostty reads App Support, not the XDG path. Prefer whichever config
  # already exists there so we never theme a file Ghostty ignores.
  local cfg="$dir/config"
  local mac_cfg="$HOME/Library/Application Support/com.mitchellh.ghostty/config.ghostty"
  local font_configs=("$dir/config" "$dir/config.ghostty")
  if [[ "$(uname -s)" == "Darwin" ]]; then
    font_configs+=("$mac_cfg" "${mac_cfg%.ghostty}")
    [[ ! -e "$mac_cfg" ]] || cfg="$mac_cfg"
  fi
  say "editing $cfg"
  backup "$cfg"
  if grep -qE "^\s*theme\s*=\s*$THEME\s*$" "$cfg" 2>/dev/null; then
    say "$cfg already uses $THEME"
  elif grep -qE '^\s*theme\s*=' "$cfg" 2>/dev/null; then
    local old
    old="$(grep -m1 -E '^\s*theme\s*=' "$cfg")"
    python3 - "$cfg" "$THEME" <<'PY'
import re, sys
path, theme = sys.argv[1], sys.argv[2]
text = open(path).read()
text = re.sub(r'^[ \t]*theme[ \t]*=[ \t]*.*$', f'theme = {theme}', text, count=1, flags=re.M)
open(path, 'w').write(text)
PY
    say "replaced '$old' with 'theme = $THEME' in $cfg"
  else
    ensure_block "$cfg" "theme = $THEME" "theme = $THEME"
  fi
  # Included files can already define a font, so leave those configs alone.
  if ! grep -qsE '^[[:space:]]*(font-family|config-file)[[:space:]]*=' "${font_configs[@]}"; then
    printf '\n' >> "$cfg"
    python3 - "$ROOT/palette.json" >> "$cfg" <<'PY'
import json, sys
for family in json.load(open(sys.argv[1]))["font_families"]:
    print(f"font-family = {family}")
PY
  fi
  say "Ghostty: reload with cmd+shift+, or restart terminal"
}

install_omp() {
  local dir="${OMP_AGENT_DIR:-$HOME/.omp/agent}"
  mkdir -p "$dir/themes"
  cp "$DIST/omp/$THEME.json" "$dir/themes/$THEME.json"
  [[ -f "$DIST/omp/$THEME-light.json" ]] && cp "$DIST/omp/$THEME-light.json" "$dir/themes/$THEME-light.json"
  say "installed $dir/themes/$THEME.json"

  # Apply the jcode-style status line: plain right-aligned row, no borders.
  local omp_bin
  if [[ -x "$HOME/.bun/bin/omp" ]]; then
    omp_bin="$HOME/.bun/bin/omp"
  else
    omp_bin="$(command -v omp || true)"
  fi
  if [[ -n "$omp_bin" ]]; then
    python3 - "$DIST/omp/statusline.json" "$omp_bin" "$THEME" <<'PY'
import json, subprocess, sys
settings, omp, theme = sys.argv[1], sys.argv[2], sys.argv[3]
for key, value in json.load(open(settings)).items():
    if key == "theme.dark":
        value = theme
    elif key == "theme.light":
        value = f"{theme}-light"
    arg = json.dumps(value) if isinstance(value, (list, bool)) else str(value)
    subprocess.run([omp, "config", "set", key, arg], check=False,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
PY
    "$omp_bin" config set theme.light "$THEME-light" >/dev/null 2>&1 || true
    say "applied jcode-style status line via omp config"
  else
    say "omp not found; apply $DIST/omp/statusline.json with 'omp config set'"
  fi
}

install_jcode() {
  local cfg="${JCODE_CONFIG:-$HOME/.jcode/config.toml}"
  mkdir -p "$(dirname "$cfg")"
  touch "$cfg"
  backup "$cfg"
  python3 - "$cfg" "$DIST/jcode/$THEME.toml" <<'PY'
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
  cp "$DIST/nvim/colors/$THEME.lua" "$dir/colors/$THEME.lua"
  say "installed $dir/colors/$THEME.lua"
  local spec="$dir/lua/plugins/$THEME.lua"
  if [[ ! -e "$spec" ]]; then
    cat > "$spec" <<LUA
-- $TITLE colorscheme (installed by $THEME/scripts/install.sh)
return {
  { "LazyVim/LazyVim", opts = { colorscheme = "$THEME" } },
}
LUA
    say "installed $spec (LazyVim picks up $TITLE)"
  else
    say "$spec exists; leaving it (set colorscheme = \"$THEME\" manually)"
  fi
}

install_fzf() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/$THEME"
  mkdir -p "$dir"
  local opts
  opts="$(grep -v '^#' "$DIST/fzf/$THEME.sh" | paste -sd' ')"
  {
    echo "# $TITLE fzf colors (generated)"
    printf "export FZF_DEFAULT_OPTS='$FZF_DEFAULT_OPTS %s'\n" "$opts"
  } > "$dir/fzf.sh"
  say "installed $dir/fzf.sh"
  local rc="${ZDOTDIR:-$HOME}/.zshrc"
  backup "$rc"
  ensure_block "$rc" "$THEME/fzf.sh" "[[ -f \"\$HOME/.config/$THEME/fzf.sh\" ]] && source \"\$HOME/.config/$THEME/fzf.sh\""
}

install_btop() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/btop/themes"
  mkdir -p "$dir"
  cp "$DIST/btop/$THEME.theme" "$dir/$THEME.theme"
  say "installed $dir/$THEME.theme"
  say "Enable with: color_theme = \"$THEME\" in btop.conf"
}

install_gitui() {
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/gitui"
  mkdir -p "$dir"
  backup "$dir/theme.ron"
  cp "$DIST/gitui/$THEME.ron" "$dir/theme.ron"
  say "installed $dir/theme.ron (gitui loads theme.ron from its config dir)"
}

install_jj() {
  local cfg="${XDG_CONFIG_HOME:-$HOME/.config}/jj/config.toml"
  mkdir -p "$(dirname "$cfg")"
  touch "$cfg"
  backup "$cfg"
  # Replace an existing block for this theme, or append one. jj errors outright
  # on a duplicate [colors] key, so this must never stack blocks.
  python3 - "$cfg" "$DIST/jj/$THEME-colors.toml" "$THEME" <<'PY'
import re, sys
cfg_path, theme_path, theme = sys.argv[1], sys.argv[2], sys.argv[3]
body = open(theme_path).read().split("[colors]", 1)[1].strip("\n")
block = "# >>> %s >>>\n[colors]\n%s\n# <<< %s <<<\n" % (theme, body, theme)
text = open(cfg_path).read()
pattern = re.compile(r"^# >>> %s >>>.*?^# <<< %s <<<\n?" % (theme, theme), re.M | re.S)
if pattern.search(text):
    text = pattern.sub(block, text)
else:
    text = text.rstrip("\n") + "\n\n" + block
open(cfg_path, "w").write(text)
PY
  say "updated $cfg"
}

install_vscode() {
  local version
  version="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$DIST/vscode/$THEME-theme/package.json")"
  local target
  for target in "$HOME/.vscode-oss/extensions" "$HOME/.vscode/extensions"; do
    local base
    base="$(dirname "$target")"
    [[ -d "$base" ]] || continue
    mkdir -p "$target"
    rm -rf "${target:?}/$THEME-theme-$version"
    cp -R "$DIST/vscode/$THEME-theme" "$target/$THEME-theme-$version"
    say "installed $target/$THEME-theme-$version"
  done

  # Point the user settings at the theme. JSON with comments is the real format,
  # so edit textually rather than round-tripping through a JSON parser.
  local settings
  for settings in "$HOME/Library/Application Support/VSCodium/User/settings.json" \
                  "$HOME/.config/VSCodium/User/settings.json" \
                  "$HOME/Library/Application Support/Code/User/settings.json" \
                  "$HOME/.config/Code/User/settings.json"; do
    [[ -e "$settings" ]] || continue
    backup "$settings"
    python3 - "$settings" "$TITLE" <<'PY'
import re, sys
path, title = sys.argv[1], sys.argv[2]
text = open(path).read()
if re.search(r'"workbench\.colorTheme"\s*:', text):
    text = re.sub(r'("workbench\.colorTheme"\s*:\s*)"[^"]*"', rf'\1"{title}"', text, count=1)
else:
    stripped = text.rstrip().rstrip("}").rstrip()
    sep = "" if stripped.endswith("{") else ","
    text = stripped + f'{sep}\n  "workbench.colorTheme": "{title}"\n}}\n'
open(path, "w").write(text)
PY
    say "set workbench.colorTheme = \"$TITLE\" in $settings"
  done
  say "VSCodium: choose '$TITLE' in Preferences: Color Theme"
}

install_zed() {
  # Zed keeps its config under ~/.config/zed on macOS as well as Linux.
  local dir="${XDG_CONFIG_HOME:-$HOME/.config}/zed"
  mkdir -p "$dir/themes"
  cp "$DIST/zed/$THEME-theme/themes/$THEME.json" "$dir/themes/$THEME.json"
  say "installed $dir/themes/$THEME.json"

  # Zed settings are JSONC. Edit textually, like the VS Code installer, so
  # comments and unrelated keys survive. A theme can be a string or a
  # light/dark object; either form is replaced with the family name.
  local settings="$dir/settings.json"
  if [[ -e "$settings" ]]; then
    backup "$settings"
    python3 - "$settings" "$TITLE" <<'PY'
import re, sys
path, title = sys.argv[1], sys.argv[2]
text = open(path).read()
pattern = re.compile(r'("theme"\s*:\s*)(?:"[^"]*"|\{[^{}]*\})')
if pattern.search(text):
    text = pattern.sub(rf'\1"{title}"', text, count=1)
else:
    stripped = text.rstrip().rstrip("}").rstrip()
    sep = "" if stripped.endswith("{") else ","
    text = stripped + f'{sep}\n  "theme": "{title}"\n}}\n'
open(path, "w").write(text)
PY
    say "set theme = \"$TITLE\" in $settings"
  else
    say "no $settings yet; set \"theme\": \"$TITLE\" after first launch"
  fi
  say "Zed: reload the window, then choose '$TITLE' in the theme picker"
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
    vscode) install_vscode ;;
    zed) install_zed ;;
    all)
      install_ghostty; install_omp; install_jcode; install_starship
      install_nvim; install_fzf; install_btop; install_gitui; install_jj
      install_vscode; install_zed ;;
    *) echo "unknown target: $target" >&2; exit 2 ;;
  esac
done
echo "Done."
