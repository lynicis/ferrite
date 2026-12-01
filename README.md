# Ferrite

One neutral palette, generated into the config format of every tool I use.

Ferrite is a grey-on-black theme with color rationed down to where it carries
meaning: blue for the user, green for the agent, purple for accent, pink for
notices, plus git state and diagnostics. It follows how jcode actually paints its
TUI, so an agentic coding setup feels calm and readable for long sessions.

Named for the dark grey iron mineral, because the palette is grey and dark.

## Matching jcode

The palette is not invented. It was sampled from a live jcode session captured
through a pty, then cross-checked against the `rgb(...)` literals in
`crates/jcode-tui-style/src/palette_literals.rs` in the jcode source. Two findings
drove the design:

1. **jcode paints zero background fills.** A real session emitted `38;2;…`
   (foreground) escapes and not a single `48;2;…` (background) escape. Every
   message, tool row and status line sits on the terminal background. Themes in
   `dist/` therefore mark panel fills as `terminal`, and omp receives `""`.
2. **The ink is flat grey, and color is rationed.** Measured values:

   | Role | jcode on screen | Ferrite |
   | --- | --- | --- |
   | border | `rgb(70,70,80)` | `#464646` |
   | dim | `rgb(140,140,150)` | `#8c8c8c` |
   | muted | `rgb(175,175,190)` | `#afafaf` |
   | faint | `rgb(80,80,80)` | `#505050` |
   | user | `rgb(138,180,248)` | `#8ab4f8` |
   | success | `rgb(100,200,100)` | `#64c864` |
   | error | `rgb(255,80,80)` | `#ff5050` |
   | system | `rgb(255,135,200)` | `#ff87c8` |
   | branch | `rgb(150,170,140)` | `#96aa8c` |

   The neutrals are deliberately flat (`#dcdcdc`, `#afafaf`, `#8c8c8c`,
   `#464646`): equal RGB channels, no colour cast. What makes a tool look like
   jcode is *not* a tinted grey, and not a colored prompt: it is a gray ramp plus
   color reserved for git state, errors and the agent. A prompt whose username and
   path are blue reads as "someone's theme", not as jcode.

The canvas is `#000000` so the terminal and the editor agree on black, and the
selection is a neutral `#2e2e2e` lift. A light variant is derived from the same
hues the way jcode adapts for light terminals.

## Why a repo

A theme that lives in ten config files rots. Edit one, forget the others, and the
terminal background no longer matches the prompt, the editor, or the pickers.
Ferrite keeps a **single source of truth** in `palette.json` and generates every
artifact from it. Change one hex value, run `make`, and the whole toolchain moves
together.

```
palette.json -> scripts/generate.py -> dist/{ghostty,omp,jcode,starship,nvim,fzf,btop,gitui,jj,vscode,zed}
```

## Install

```bash
git clone git@github.com:lynicis/ferrite.git ~/Projects/ferrite
cd ~/Projects/ferrite
make                 # regenerate dist/ from palette.json
./scripts/install.sh all
```

Install one tool at a time if you prefer:

```bash
./scripts/install.sh ghostty
./scripts/install.sh omp
./scripts/install.sh jcode
./scripts/install.sh starship
./scripts/install.sh nvim
./scripts/install.sh fzf
./scripts/install.sh btop
./scripts/install.sh gitui
./scripts/install.sh jj
./scripts/install.sh vscode
./scripts/install.sh zed
```

Every file the installer overwrites is backed up beside itself as
`*.<theme>-backup-<timestamp>`. Re-running is safe: the blocks it adds to
`ghostty config`, `.zshrc`, `config.toml` and `config.yml` are marked and inserted
only once, and theme lines are replaced rather than duplicated.

| Tool | Where it lands | Activation |
| --- | --- | --- |
| Ghostty | `~/.config/ghostty/themes/ferrite` (+ `ferrite-light`) | `theme = ferrite` in the config Ghostty reads |
| oh-my-pi | `~/.omp/agent/themes/ferrite{,-light}.json` + `dist/omp/statusline.json` | applied via `omp config set` |
| jcode | `[display.colors]` in `~/.jcode/config.toml` | live, or next launch |
| Starship | `~/.config/starship.toml` | next prompt |
| Neovim | `~/.config/nvim/colors/ferrite.lua` | LazyVim picks it up via `lua/plugins/ferrite.lua` |
| fzf | `~/.config/ferrite/fzf.sh`, sourced from `.zshrc` | new shell |
| btop | `~/.config/btop/themes/ferrite.theme` | `color_theme = "ferrite"` in `btop.conf` |
| gitui | `~/.config/gitui/theme.ron` | loaded at startup |
| jj | `[colors]` block in `~/.config/jj/config.toml` | next `jj` command |
| VS Code / VSCodium | `~/.vscode-oss/extensions/ferrite-theme-0.1.0` | `workbench.colorTheme` set to `Ferrite` |
| Zed | `~/.config/zed/themes/ferrite.json` | `"theme": "Ferrite"` in `~/.config/zed/settings.json` |

## VS Code / VSCodium

`dist/vscode/ferrite-theme/` is a complete, loadable extension: manifest, a dark
theme and a light theme in one package. It contributes two themes, **Ferrite** and
**Ferrite Light**.

Install it from the Extensions view by searching for **Ferrite**, or from a
terminal:

```bash
# VS Code Marketplace
code --install-extension lynicis.ferrite-theme

# Open VSX (VSCodium, code-server, Gitpod)
codium --install-extension lynicis.ferrite-theme
```

The installer copies it into every extensions directory that exists
(`~/.vscode-oss/extensions`, `~/.vscode/extensions`) and sets
`workbench.colorTheme` in every `settings.json` it finds, editing the file
textually because the real format is JSON with comments.

Build a `.vsix` locally with `make vsix`, or package and publish to both
registries with:

```bash
VSCE_PAT=... OVSX_PAT=... make publish
```

`VSCE_PAT` is an Azure DevOps token with the Marketplace **Manage** scope;
`OVSX_PAT` is an open-vsx.org access token. Either one may be omitted to publish
to only one registry.

The same tokens power `.github/workflows/publish.yml`: add them as repository
secrets (`VSCE_PAT`, `OVSX_PAT`) and publish a GitHub release, or run the
workflow manually. Set the repository variable `OVSX_TRUSTED_PUBLISHER=true` to
use Open VSX trusted publishing instead of a long-lived token.

## Zed

`dist/zed/ferrite-theme/` is a complete Zed theme extension: an
`extension.toml` manifest, `themes/ferrite.json` holding both variants, a
`LICENSE` and a README. The family sits in one JSON document, so the picker
shows **Ferrite** and **Ferrite Light**. Zed reads config from `~/.config/zed`
on macOS as well as Linux, and its settings file is JSONC, so the installer
edits the `theme` key textually and leaves comments alone.

Install it from the Extensions view by searching for **Ferrite**, or copy the
theme file and point Zed at it:

```bash
./scripts/install.sh zed
```

If Zed has not been launched yet, set it by hand after the first run:

```json
{
  "theme": "Ferrite"
}
```

The dark variant keeps the black canvas and greys from the terminal themes,
with Zed's panels, tabs and status bar left transparent to match jcode's
fill-less TUI. Syntax colors follow the same roles as the nvim and VS Code
targets: purple keywords, green functions and strings, cyan types and numbers,
pink operators, and neutral punctuation.

## oh-my-pi status line

oh-my-pi's default composer draws a framed or filled status bar. Ferrite strips
that back to jcode's layout: one plain right-aligned row, space-separated groups,
no separators, no fill, no hook banner.

`scripts/generate.py` writes `dist/omp/statusline.json`, and
`scripts/install.sh omp` applies every key through `omp config set`:

| Key | Value | Effect |
| --- | --- | --- |
| `composer.shape` | `borderless` | no box or rule around the prompt |
| `statusLine.preset` | `custom` | use the explicit segment lists |
| `statusLine.separator` | `none` | plain spaces between groups |
| `statusLine.transparent` | `true` | terminal background, no filled bar |
| `statusLine.sessionAccent` | `false` | no accent tint on borders and gap |
| `statusLine.contextLine` | `off` | no context gauge on the composer line |
| `statusLine.showHookStatus` | `false` | no hook messages under the line |
| `statusLine.compactThinkingLevel` | `true` | thinking level folds into the model name |
| `statusLine.leftSegments` | `[]` | empty left side |
| `statusLine.rightSegments` | `path, git, context_pct, model` | jcode's fact order |

To change the fact order, edit `rightSegments` in `scripts/generate.py` and
re-run `make && ./scripts/install.sh omp`.

## Editing

1. Change values in `palette.json` (surfaces and ink under `colors`, terminal ANSI
   slots under `ansi`, panel fills under `fills`).
2. `make`
3. `./scripts/install.sh all`

Do not edit files in `dist/`; they are overwritten. Renaming the palette is a
one-line change: set `name` in `palette.json` and every file, config key and
`colorscheme` name follows.

## The palette

| Role | Hex | Used for |
| --- | --- | --- |
| canvas | `#000000` | terminal background, editor background |
| surface | `#121212` | raised panels, status line fill |
| surface_alt | `#1a1a1a` | cursor line, floats |
| overlay | `#2e2e2e` | selection |
| border | `#464646` | borders and rules |
| border_muted | `#2b2b2b` | divider lines |
| text | `#dcdcdc` | primary text |
| text_muted | `#afafaf` | labels, paths |
| text_dim | `#8c8c8c` | comments, tool output, change ids |
| text_faint | `#505050` | line numbers, hints |
| user | `#8ab4f8` | user accent |
| ai | `#81c784` | assistant accent, strings, functions |
| accent | `#ba8bff` | brand accent, keywords |
| system | `#ff87c8` | system notices, prompt glyph |
| info | `#8cb4ff` | informational highlights, types |
| asap | `#6ed2ff` | numbers, spinners |
| queued | `#ffc107` | queued work, constants |
| success | `#64c864` | additions, clean git |
| warning | `#ffc864` | warnings, dirty git |
| error | `#ff5050` | errors, deletions |
| header_icon | `#78d2e6` | types, header icon |
| header_name | `#bed2eb` | model name |
| file_link | `#8cb4ff` | file paths in prose |
| branch_muted | `#96aa8c` | git branch, jj bookmarks |

## Verified effective state

Config files on disk are not proof a tool is themed. Each tool was checked
against what it actually resolved:

| Tool | Check | Result |
| --- | --- | --- |
| Ghostty | `ghostty +show-config` | `background = #000000`, ferrite palette |
| oh-my-pi | `omp config get theme.dark` | `ferrite` |
| Neovim | `nvim --headless "+lua print(vim.g.colors_name)"` | `ferrite` |
| Starship | `starship prompt` | grey `38;2;175;175;175`, no blue |
| gitui | pty capture of a live run | `38;2;…` from the palette |
| jj | `jj --color always log` in a scratch repo | grey ids, coloured git state |
| jcode | `[display.colors]` table parsed | 22 roles |
| VSCodium | settings + extension manifest | `workbench.colorTheme = Ferrite` |

Three traps worth remembering:

- **Ghostty on macOS reads `~/Library/Application Support/com.mitchellh.ghostty/config.ghostty`**,
  not `~/.config/ghostty/config`. Writing the XDG path silently does nothing.
- **gitui rejects bare `Rgb` tuples** like `Some((186, 139, 255))` and any unknown
  key (e.g. `line_break`, a symbol not a color), then falls back to its default
  theme without an error. Use `Some(Rgb(r, g, b))` and only real color keys.
- **jj matches color keys against the full label path** (`"log commit change_id"`,
  not `"change_id"`) and hard-errors on duplicate keys, so the installer replaces
  a marked block instead of appending.

Tools with no Ferrite target: `bat`, `delta`, `lazygit`, `tmux`, `helix`, `yazi`,
`zellij` (not installed), and `btop` (theme staged, app not installed).

## Adding a tool

Add a renderer to `scripts/generate.py` (or its own module, as
`scripts/vscode_theme.py` is), write to `dist/<tool>/`, and add an
`install_<tool>` function plus a case to `scripts/install.sh`. Everything reads
from the same `C`/`A` dicts, so a new tool inherits the palette for free.
