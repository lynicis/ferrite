#!/usr/bin/env python3
"""Generate every tool theme from palette.json.

One palette, many consumers. Edit palette.json, run `make`, and every file in
dist/ is rewritten. Nothing in dist/ should be edited by hand.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
PALETTE = json.loads((ROOT / "palette.json").read_text())
C = PALETTE["colors"]
A = PALETTE["ansi"]
NAME = PALETTE["name"]
APPEARANCE = PALETTE["appearance"]


def strip_hex(value: str) -> str:
    return value.lstrip("#")


def write(rel: str, content: str) -> None:
    path = DIST / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"  wrote dist/{rel}")


# ---------------------------------------------------------------- ghostty
def ghostty() -> None:
    lines = [
        f"# {NAME} for Ghostty",
        "# Generated from palette.json - do not edit by hand.",
        "",
        f"background = {strip_hex(C['canvas'])}",
        f"foreground = {strip_hex(C['text'])}",
        f"cursor-color = {strip_hex(C['accent'])}",
        f"cursor-text = {strip_hex(C['canvas'])}",
        f"selection-background = {strip_hex(C['overlay'])}",
        f"selection-foreground = {strip_hex(C['text'])}",
        "",
    ]
    order = [
        "black", "red", "green", "yellow", "blue", "magenta", "cyan", "white",
        "bright_black", "bright_red", "bright_green", "bright_yellow",
        "bright_blue", "bright_magenta", "bright_cyan", "bright_white",
    ]
    for index, key in enumerate(order):
        lines.append(f"palette = {index}=#{strip_hex(A[key])}")
    write("ghostty/polaris", "\n".join(lines) + "\n")


# ---------------------------------------------------------------- omp
def omp() -> None:
    # omp's theme format: named vars plus semantic color keys.
    # See @oh-my-pi/pi-tui/src/theme/schema.ts for the full key list.
    theme = {
        "name": NAME,
        "vars": {
            "user": C["user"],
            "ai": C["ai"],
            "accent": C["accent"],
            "system": C["system"],
            "info": C["info"],
            "asap": C["asap"],
            "queued": C["queued"],
            "success": C["success"],
            "warning": C["warning"],
            "error": C["error"],
            "text": C["text"],
            "muted": C["text_muted"],
            "dim": C["text_dim"],
            "faint": C["text_faint"],
            "border": C["border"],
            "borderMuted": C["border_muted"],
            "surface": C["surface"],
            "surfaceAlt": C["surface_alt"],
            "overlay": C["overlay"],
            "headerIcon": C["header_icon"],
            "headerName": C["header_name"],
            "fileLink": C["file_link"],
            "errorBg": C["error_bg"],
            "canvas": C["canvas"],
        },
        "colors": {
            "accent": "accent",
            "border": "border",
            "borderAccent": "accent",
            "borderMuted": "borderMuted",
            "success": "success",
            "error": "error",
            "warning": "warning",
            "muted": "muted",
            "dim": "dim",
            "text": "text",
            "assistantMessageText": "text",
            "thinkingText": "muted",
            "userMessageText": "text",
            "customMessageText": "text",
            "customMessageLabel": "system",
            "toolTitle": "text",
            "toolOutput": "muted",
            "mdHeading": "accent",
            "mdLink": "user",
            "mdExtensionLink": "fileLink",
            "mdLinkUrl": "asap",
            "mdCode": "ai",
            "mdCodeBlock": "text",
            "mdCodeBlockBorder": "border",
            "mdQuote": "muted",
            "mdQuoteBorder": "border",
            "mdHr": "border",
            "mdListBullet": "accent",
            "toolDiffAdded": "success",
            "toolDiffRemoved": "error",
            "toolDiffContext": "dim",
            "syntaxComment": "dim",
            "syntaxKeyword": "accent",
            "syntaxFunction": "ai",
            "syntaxVariable": "text",
            "syntaxString": "queued",
            "syntaxNumber": "asap",
            "syntaxType": "headerIcon",
            "syntaxOperator": "system",
            "syntaxPunctuation": "muted",
            "thinkingOff": "dim",
            "thinkingMinimal": "muted",
            "thinkingLow": "info",
            "thinkingMedium": "headerIcon",
            "thinkingHigh": "accent",
            "thinkingXhigh": "system",
            "thinkingMax": "queued",
            "bashMode": "ai",
            "pythonMode": "queued",
            "btwMode": "asap",
            "statusLineSep": "border",
            "statusLineModel": "accent",
            "statusLinePath": "headerName",
            "statusLineGitClean": "success",
            "statusLineGitDirty": "warning",
            "statusLineContext": "muted",
            "statusLineSpend": "queued",
            "statusLineStaged": "success",
            "statusLineDirty": "warning",
            "statusLineUntracked": "muted",
            "statusLineOutput": "asap",
            "statusLineCost": "queued",
            "statusLineSubagents": "headerIcon",
            "subagent1": "user",
            "subagent2": "ai",
            "subagent3": "accent",
            "subagent4": "queued",
            "subagent5": "asap",
            "subagent6": "system",
            "selectedBg": "overlay",
            "userMessageBg": "surface",
            "customMessageBg": "surfaceAlt",
            "toolPendingBg": "surface",
            "toolSuccessBg": "surface",
            "toolErrorBg": "errorBg",
            "statusLineBg": "surface",
        },
        "export": {
            "pageBg": "canvas",
            "cardBg": "surface",
            "infoBg": "surfaceAlt",
        },
        "terminal": {
            "background": "canvas",
            "foreground": "text",
            "chrome": "surface",
            "widget": "surfaceAlt",
            "ansi": [
                A["black"], A["red"], A["green"], A["yellow"],
                A["blue"], A["magenta"], A["cyan"], A["white"],
                A["bright_black"], A["bright_red"], A["bright_green"],
                A["bright_yellow"], A["bright_blue"], A["bright_magenta"],
                A["bright_cyan"], A["bright_white"],
            ],
        },
    }
    write("omp/polaris.json", json.dumps(theme, indent=2) + "\n")

    # jcode-style status line: one plain right-aligned row, no separators, no
    # fill, no hook banner. Applied by scripts/install.sh via `omp config set`.
    status = {
        "theme.dark": NAME,
        "composer.shape": "borderless",
        "statusLine.preset": "custom",
        "statusLine.separator": "none",
        "statusLine.transparent": True,
        "statusLine.sessionAccent": False,
        "statusLine.contextLine": "off",
        "statusLine.showHookStatus": False,
        "statusLine.compactThinkingLevel": True,
        "statusLine.leftSegments": [],
        "statusLine.rightSegments": ["path", "git", "context_pct", "model"],
    }
    write("omp/statusline.json", json.dumps(status, indent=2) + "\n")


# ---------------------------------------------------------------- jcode
def jcode() -> None:
    # jcode reads [display.colors] with #rrggbb values.
    roles = {
        "user": C["user"],
        "ai": C["ai"],
        "tool": C["text_dim"],
        "file_link": C["file_link"],
        "dim": C["text_faint"],
        "accent": C["accent"],
        "system": C["system"],
        "queued": C["queued"],
        "asap": C["asap"],
        "pending": C["text_dim"],
        "user_text": C["text"],
        "user_bg": C["surface"],
        "ai_text": C["text"],
        "header_icon": C["header_icon"],
        "header_name": C["header_name"],
        "header_session": C["text"],
        "success": C["success"],
        "warning": C["warning"],
        "error": C["error"],
        "info": C["info"],
        "border": C["border"],
        "selection_bg": C["overlay"],
    }
    lines = ["# Polaris for jcode.", "# Generated from palette.json - do not edit by hand.", "", "[display.colors]"]
    for key, value in roles.items():
        lines.append(f'{key} = "{value}"')
    write("jcode/polaris.toml", "\n".join(lines) + "\n")


# ---------------------------------------------------------------- starship
def starship() -> None:
    def s(key: str) -> str:
        return C[key]

    content = f"""# Polaris for Starship.
# Generated from palette.json - do not edit by hand.
# Drop-in replacement for ~/.config/starship.toml (or merge the [palettes] block).

add_newline = false
palette = "polaris"
command_timeout = 1000

format = \"\"\"
$username\\
$directory\\
$direnv\\
$python\\
$git_branch\\
$git_status\\
$git_state\\
$character\"\"\"

[palettes.polaris]
user = "{s('user')}"
directory = "{s('ai')}"
branch = "{s('asap')}"
staged = "{s('success')}"
modified = "{s('queued')}"
untracked = "{s('accent')}"
clean = "{s('success')}"
behind = "{s('text_muted')}"
error = "{s('error')}"
python = "{s('warning')}"
state = "{s('info')}"
label = "{s('text_muted')}"

[username]
show_always = true
style_user = "user"
style_root = "bold error"
format = "[$user]($style) "

[directory]
style = "directory"
format = "in [$path]($style) "
truncation_length = 3
truncate_to_repo = false

[python]
style = "python"
format = "(with [$virtualenv]($style) )"

[git_branch]
style = "branch"
format = "on [$branch]($style) "

[git_status]
style = ""
format = "$all_status$ahead_behind"
staged = "[●](staged) "
modified = "[●](modified) "
untracked = "[●](untracked) "
renamed = "[●](staged) "
deleted = "[●](modified) "
conflicted = "[●](bold error) "
ahead = "[⇡${{count}}](behind) "
behind = "[⇣${{count}}](behind) "

[git_state]
style = "state"
format = "performing a [$state( $progress_current/$progress_total)]($style) "

[character]
success_symbol = "[λ](branch) "
error_symbol = "[λ](bold error) "

[direnv]
disabled = false
"""
    write("starship/starship.toml", content)


# ---------------------------------------------------------------- nvim
def nvim() -> None:
    def hl(group: str, fg: str | None = None, bg: str | None = None, extra: str = "") -> str:
        parts = []
        if fg:
            parts.append(f"guifg={fg}")
        if bg:
            parts.append(f"guibg={bg}")
        if extra:
            parts.append(extra)
        return f"  vim.api.nvim_set_hl(0, '{group}', {{ {', '.join(parts)} }})"

    lines = [
        "-- Polaris for Neovim.",
        "-- Generated from palette.json - do not edit by hand.",
        "-- Requires Neovim 0.9+ (with termguicolors).",
        "",
        "vim.cmd('hi clear')",
        "if vim.fn.exists('syntax_on') == 1 then vim.cmd('syntax reset') end",
        "vim.o.background = 'dark'",
        "vim.o.termguicolors = true",
        "vim.g.colors_name = 'polaris'",
        "",
        f"local c = {{",
        f"  canvas = '{C['canvas']}',",
        f"  surface = '{C['surface']}',",
        f"  surface_alt = '{C['surface_alt']}',",
        f"  overlay = '{C['overlay']}',",
        f"  border = '{C['border']}',",
        f"  text = '{C['text']}',",
        f"  muted = '{C['text_muted']}',",
        f"  dim = '{C['text_dim']}',",
        f"  faint = '{C['text_faint']}',",
        f"  user = '{C['user']}',",
        f"  ai = '{C['ai']}',",
        f"  accent = '{C['accent']}',",
        f"  system = '{C['system']}',",
        f"  info = '{C['info']}',",
        f"  asap = '{C['asap']}',",
        f"  queued = '{C['queued']}',",
        f"  success = '{C['success']}',",
        f"  warning = '{C['warning']}',",
        f"  error = '{C['error']}',",
        f"}}",
        "",
        "local groups = {",
        "  Normal = { fg = c.text, bg = c.canvas },",
        "  NormalNC = { fg = c.text, bg = c.canvas },",
        "  NormalFloat = { fg = c.text, bg = c.surface },",
        "  FloatBorder = { fg = c.border, bg = c.surface },",
        "  FloatTitle = { fg = c.accent, bg = c.surface },",
        "  Comment = { fg = c.dim, italic = true },",
        "  Constant = { fg = c.queued },",
        "  String = { fg = c.ai },",
        "  Character = { fg = c.ai },",
        "  Number = { fg = c.asap },",
        "  Boolean = { fg = c.asap },",
        "  Identifier = { fg = c.text },",
        "  Function = { fg = c.ai },",
        "  Statement = { fg = c.accent },",
        "  Conditional = { fg = c.accent },",
        "  Repeat = { fg = c.accent },",
        "  Keyword = { fg = c.accent },",
        "  Operator = { fg = c.system },",
        "  Type = { fg = c.info },",
        "  Structure = { fg = c.info },",
        "  Special = { fg = c.queued },",
        "  PreProc = { fg = c.system },",
        "  Include = { fg = c.accent },",
        "  Error = { fg = c.error },",
        "  Todo = { fg = c.canvas, bg = c.queued, bold = true },",
        "  LineNr = { fg = c.faint },",
        "  CursorLineNr = { fg = c.accent, bold = true },",
        "  CursorLine = { bg = c.surface_alt },",
        "  CursorColumn = { bg = c.surface_alt },",
        "  ColorColumn = { bg = c.surface_alt },",
        "  SignColumn = { fg = c.dim, bg = c.canvas },",
        "  FoldColumn = { fg = c.dim, bg = c.canvas },",
        "  Visual = { bg = c.overlay },",
        "  Search = { fg = c.canvas, bg = c.queued },",
        "  IncSearch = { fg = c.canvas, bg = c.accent },",
        "  MatchParen = { fg = c.system, bold = true },",
        "  Pmenu = { fg = c.text, bg = c.surface },",
        "  PmenuSel = { fg = c.text, bg = c.overlay, bold = true },",
        "  PmenuSbar = { bg = c.surface_alt },",
        "  PmenuThumb = { bg = c.border },",
        "  StatusLine = { fg = c.text, bg = c.surface },",
        "  StatusLineNC = { fg = c.muted, bg = c.surface },",
        "  WinSeparator = { fg = c.border },",
        "  VertSplit = { fg = c.border },",
        "  TabLine = { fg = c.muted, bg = c.surface },",
        "  TabLineSel = { fg = c.text, bg = c.overlay, bold = true },",
        "  TabLineFill = { bg = c.surface },",
        "  Title = { fg = c.accent, bold = true },",
        "  Directory = { fg = c.user },",
        "  DiagnosticError = { fg = c.error },",
        "  DiagnosticWarn = { fg = c.warning },",
        "  DiagnosticInfo = { fg = c.info },",
        "  DiagnosticHint = { fg = c.ai },",
        "  DiagnosticVirtualTextError = { fg = c.error, bg = c.surface },",
        "  DiagnosticVirtualTextWarn = { fg = c.warning, bg = c.surface },",
        "  DiagnosticVirtualTextInfo = { fg = c.info, bg = c.surface },",
        "  DiagnosticVirtualTextHint = { fg = c.ai, bg = c.surface },",
        "  DiffAdd = { fg = c.success, bg = c.surface },",
        "  DiffChange = { fg = c.warning, bg = c.surface },",
        "  DiffDelete = { fg = c.error, bg = c.surface },",
        "  DiffText = { fg = c.asap, bg = c.surface_alt },",
        "  GitSignsAdd = { fg = c.success },",
        "  GitSignsChange = { fg = c.warning },",
        "  GitSignsDelete = { fg = c.error },",
        "  SpellBad = { undercurl = true, sp = c.error },",
        "  SpellCap = { undercurl = true, sp = c.warning },",
        "  SpellLocal = { undercurl = true, sp = c.info },",
        "  SpellRare = { undercurl = true, sp = c.accent },",
        "}",
        "",
        "for group, spec in pairs(groups) do",
        "  vim.api.nvim_set_hl(0, group, spec)",
        "end",
        "",
    ]
    write("nvim/colors/polaris.lua", "\n".join(lines))


# ---------------------------------------------------------------- fzf
def fzf() -> None:
    content = "\n".join(
        [
            f"--color=fg:{C['text']},bg:{C['canvas']},hl:{C['accent']}",
            f"--color=fg+:{C['text']},bg+:{C['surface_alt']},hl+:{C['accent']}",
            f"--color=info:{C['text_muted']},prompt:{C['user']},pointer:{C['accent']}",
            f"--color=marker:{C['success']},spinner:{C['asap']},header:{C['info']}",
            f"--color=border:{C['border']},label:{C['text_muted']}",
            f"--color=query:{C['text']},disabled:{C['text_dim']},preview-fg:{C['text_muted']},preview-bg:{C['surface']}",
            f"--color=selected-fg:{C['text']},selected-bg:{C['overlay']}",
        ]
    )
    write("fzf/polaris.sh", content + "\n")


# ---------------------------------------------------------------- btop
def btop() -> None:
    content = f"""# Polaris for btop.
# Generated from palette.json - do not edit by hand.
# Merge this into ~/.config/btop/btop.conf

color_theme = "polaris"

[theme]
theme[main_bg] = "{C['canvas']}"
theme[main_fg] = "{C['text']}"
theme[title] = "{C['accent']}"
theme[hi_fg] = "{C['asap']}"
theme[selected_bg] = "{C['overlay']}"
theme[selected_fg] = "{C['text']}"
theme[inactive_fg] = "{C['text_dim']}"
theme[proc_misc] = "{C['user']}"
theme[cpu_box] = "{C['border']}"
theme[mem_box] = "{C['border']}"
theme[net_box] = "{C['border']}"
theme[proc_box] = "{C['border']}"
theme[div_line] = "{C['border_muted']}"
theme[temp_start] = "{C['ai']}"
theme[temp_mid] = "{C['queued']}"
theme[temp_end] = "{C['error']}"
theme[cpu_start] = "{C['ai']}"
theme[cpu_mid] = "{C['queued']}"
theme[cpu_end] = "{C['error']}"
theme[free_start] = "{C['queued']}"
theme[free_mid] = "{C['asap']}"
theme[free_end] = "{C['user']}"
theme[cached_start] = "{C['info']}"
theme[cached_end] = "{C['accent']}"
theme[available_start] = "{C['warning']}"
theme[available_end] = "{C['success']}"
theme[used_start] = "{C['accent']}"
theme[used_end] = "{C['system']}"
theme[download_start] = "{C['user']}"
theme[download_end] = "{C['accent']}"
theme[upload_start] = "{C['success']}"
theme[upload_end] = "{C['queued']}"
"""
    write("btop/polaris.theme", content)


# ---------------------------------------------------------------- gitui
def gitui() -> None:
    # gitui's theme.ron uses some(Rgb(r, g, b)); bare tuples are rejected and
    # gitui silently falls back to its default theme, so keep the Rgb wrapper.
    def rgb(key: str) -> str:
        r, g, b = (int(C[key][i : i + 2], 16) for i in (1, 3, 5))
        return f"Rgb({r}, {g}, {b})"

    entries = [
        ("selected_tab", "accent"),
        ("command_fg", "text"),
        ("selection_bg", "overlay"),
        ("selection_fg", "text"),
        ("cmdbar_bg", "surface"),
        ("disabled_fg", "text_dim"),
        ("diff_line_add", "success"),
        ("diff_line_delete", "error"),
        ("diff_file_added", "ai"),
        ("diff_file_removed", "error"),
        ("diff_file_moved", "accent"),
        ("diff_file_modified", "warning"),
        ("commit_hash", "queued"),
        ("commit_time", "asap"),
        ("commit_author", "ai"),
        ("danger_fg", "error"),
        ("push_gauge_bg", "surface"),
        ("push_gauge_fg", "text"),
        ("tag_fg", "system"),
        ("branch_fg", "asap"),
        ("block_title_focused", "accent"),
    ]
    lines = ["// Polaris for gitui.", "// Generated from palette.json - do not edit by hand.", "("]
    for key, color in entries:
        lines.append(f"  {key}: Some({rgb(color)}),")
    lines.append(")")
    write("gitui/polaris.ron", "\n".join(lines) + "\n")


def main() -> None:
    print(f"Generating {NAME} themes from palette.json")
    ghostty()
    omp()
    jcode()
    starship()
    nvim()
    fzf()
    btop()
    gitui()
    jj()
    print("Done.")


# ---------------------------------------------------------------- jj
def jj() -> None:
    # jj matches a config key against the full label path (or a prefix of it),
    # so keys look like "log commit mutable change_id". Duplicate keys are a
    # hard TOML error, which is why the table below is spelled out rather than
    # assembled from a broad prefix plus overrides.
    entries = [
        # generic commit labels (status, diff side)
        ("commit", "text"),
        ("commit node", "success"),
        ("commit change_id", "accent"),
        ("commit commit_id", "user"),
        ("commit description", "text"),
        ("commit empty", "warning"),
        ("commit author", "text_muted"),
        ("commit committer timestamp", "text_dim"),
        ("commit bookmarks", "asap"),
        ("commit separator", "border"),
        # the working-copy row has its own label path
        ("commit working_copy", "ai"),
        ("commit working_copy change_id", "accent"),
        ("commit working_copy commit_id", "user"),
        ("commit working_copy description", "text"),
        ("commit working_copy empty", "warning"),
        ("commit working_copy author", "text_muted"),
        ("commit working_copy committer timestamp", "text_dim"),
        ("commit working_copy bookmarks", "asap"),
        # log lines
        ("log commit", "text"),
        ("log commit node", "success"),
        ("log commit change_id", "accent"),
        ("log commit commit_id", "user"),
        ("log commit author", "text_muted"),
        ("log commit committer timestamp", "text_dim"),
        ("log commit description", "text"),
        ("log commit empty", "warning"),
        ("log commit root", "info"),
        ("log commit bookmarks", "asap"),
        ("log graph", "border"),
        # diffs
        ("diff", "text"),
        ("diff color_words added", "success"),
        ("diff color_words removed", "error"),
        ("diff color_words context", "text_muted"),
        ("diff color_words header", "accent"),
        ("diff summary", "info"),
        ("diff file_header", "accent"),
        ("diff hunk_header", "info"),
        # operations log
        ("op_log operation id", "asap"),
        ("op_log operation description", "text"),
        ("op_log operation time", "text_dim"),
        ("op_log operation user", "ai"),
        # conflicts
        ("conflict", "error"),
    ]
    lines = [
        "# Polaris colors for jj.",
        "# Generated from palette.json - do not edit by hand.",
        "# Installer wraps this in a marked block inside ~/.config/jj/config.toml.",
        "",
        "[colors]",
    ]
    for key, color in entries:
        lines.append(f'"{key}" = "{C[color]}"')
    write("jj/polaris-colors.toml", "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
