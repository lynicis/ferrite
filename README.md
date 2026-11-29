# Polaris

One dark palette, generated into the config format of every tool I use.

Polaris is a cool blue-slate terminal palette: near-black navy canvas, blue-tinted
gray ink, electric blue for structure, purple for accent, green for the agent,
pink for notices. It is a faithful copy of how jcode actually renders, so an
agentic TUI built on it feels calm and readable for long sessions.

## Matching jcode

The palette is not invented. It was sampled from a live jcode session captured
through a pty, then cross-checked against the `rgb(...)` literals in
`crates/jcode-tui-style/src/palette_literals.rs` in the jcode source. Two
findings drove the design:

1. **jcode paints zero background fills.** A real session emitted `38;2;…`
   (foreground) escapes and not a single `48;2;…` (background) escape. Every
   message, tool row and status line sits on the terminal background. Themes in
   `dist/` therefore mark panel fills as `terminal`, and omp receives `""`.
2. **The ink is blue-slate, not neutral gray.** Measured values, now used
   verbatim:

   | Role | jcode on screen | Polaris |
   | --- | --- | --- |
   | border | `rgb(70,70,80)` | `#464650` |
   | dim | `rgb(140,140,150)` | `#8c8c96` |
   | muted | `rgb(175,175,190)` | `#afafbe` |
   | faint | `rgb(80,80,80)` | `#505050` |
   | user | `rgb(138,180,248)` | `#8ab4f8` |
   | success | `rgb(100,200,100)` | `#64c864` |
   | error | `rgb(255,80,80)` | `#ff5050` |
   | system | `rgb(255,135,200)` | `#ff87c8` |

   Note how low the chroma is outside the accents: 4-10% saturation on every
   neutral. A neutral-gray ramp is what makes a theme look "generic" next to
   jcode; a blue-tinted one is what makes it look like jcode.

A light variant (`polaris-light`) is derived from the same hues the way jcode
adapts for light terminals, for anyone who prefers a paper background.

## Why a repo

A theme that lives in seven config files rots. Edit one, forget the others, and
your Ghostty background no longer matches your prompt, your editor, or your
pickers. Polaris keeps a **single source of truth** in `palette.json` and
generates every artifact from it. Change one hex value, run `make`, and the whole
toolchain updates together.

```
palette.json  --->  scripts/generate.py  --->  dist/{ghostty,omp,jcode,starship,nvim,fzf,btop}
```

## Install

```bash
git clone <this repo> ~/Projects/polaris
cd ~/Projects/polaris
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
```

Every file the installer overwrites is backed up beside itself as
`*.polaris-backup-<timestamp>`. Re-running the installer is safe: the blocks it
adds to `config`, `.zshrc`, and `config.toml` are marked and inserted only once.

### Tool notes

| Tool | Where it lands | Activation |
| --- | --- | --- |
| Ghostty | `~/.config/ghostty/themes/polaris` (+ `polaris-light`) | `theme = polaris` added to `config` |
| oh-my-pi | `~/.omp/agent/themes/polaris.json` + `dist/omp/statusline.json` | applied by the installer via `omp config set` |
| jcode | `[display.colors]` in `~/.jcode/config.toml` | applies live, or on next launch |
| Starship | `~/.config/starship.toml` | next prompt |
| Neovim | `~/.config/nvim/colors/polaris.lua` | LazyVim picks it up via `lua/plugins/polaris.lua` |
| fzf | `~/.config/polaris/fzf.sh`, sourced from `.zshrc` | new shell |
| btop | `~/.config/btop/themes/polaris.theme` | `color_theme = "polaris"` in `btop.conf` |
| gitui | `~/.config/gitui/theme.ron` | loaded automatically at startup |
| jj | `[colors]` block in `~/.config/jj/config.toml` | next `jj` command |

### Verified effective state

Config files on disk are not proof a tool is themed. Polaris was checked against
what each tool actually resolved:

| Tool | Check | Result |
| --- | --- | --- |
| Ghostty | `ghostty +show-config` | background `#1b1f27`, Polaris palette |
| oh-my-pi | `omp config get theme.dark` | `polaris` |
| Neovim | `nvim --headless "+lua print(vim.g.colors_name)"` | `polaris` |
| Starship | `starship prompt` | emits `#8ab4f8` user, `#81c784` dir |
| gitui | pty capture of a live run | emits `38;2;186;139;255` etc. |
| jj | `jj --color always log` in a scratch repo | emits `38;2;186;139;255`, `38;2;100;200;100` |
| jcode | `[display.colors]` table parsed | 22 roles |

Three traps worth remembering:

- **Ghostty on macOS reads `~/Library/Application Support/com.mitchellh.ghostty/config.ghostty`**,
  not `~/.config/ghostty/config`. Writing the XDG path silently does nothing.
  This repo's installer now follows `XDG_CONFIG_HOME` and prints a warning when
  the Application Support path is a different file.
- **gitui rejects bare `Rgb` tuples** like `Some((186, 139, 255))` and silently
  falls back to its default theme. The theme must use `Some(Rgb(186, 139, 255))`,
  and a single unknown key (e.g. `line_break`, which is a symbol not a color)
  silently rejects the whole file.
- **jj matches color keys against the full label path**, so a key must read
  `"log commit change_id"`, not `"change_id"`. Duplicate keys are a hard TOML
  parse error, so the installer replaces a marked block instead of appending.

Tools with no Polaris target: `bat`, `delta`, `lazygit`, `tmux`, `helix`,
`yazi`, `zellij` (not installed), and `btop` (theme staged, app not installed).

## Editing

1. Change values in `palette.json` (foregrounds under `colors`, terminal ANSI
   slots under `ansi`).
2. `make`
3. `./scripts/install.sh all`

Do not edit files in `dist/`; they are overwritten.

## oh-my-pi status line

oh-my-pi's default composer draws a framed or filled status bar. Polaris strips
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

## The palette

| Role | Hex | Used for |
| --- | --- | --- |
| canvas | `#1b1f27` | terminal background, editor background |
| surface | `#232832` | user-message panels, status line |
| surface_alt | `#2a2f3a` | cursor line, floats, secondary panels |
| overlay | `#3c3c50` | selection |
| border | `#64646e` | borders and rules |
| text | `#e6e6ee` | primary text |
| text_muted | `#a8adb8` | labels, secondary text |
| text_dim | `#787878` | comments, tool output |
| text_faint | `#505050` | line numbers, hints |
| user | `#8ab4f8` | user input accent, prompts |
| ai | `#81c784` | assistant accent, strings, functions |
| accent | `#ba8bff` | brand accent, keywords, selection |
| system | `#ffaadc` | system notices, operators |
| info | `#8cb4ff` | informational highlights, types |
| asap | `#6ed2ff` | numbers, links, spinners |
| queued | `#ffc107` | queued work, constants, warnings-adjacent |
| success | `#64c864` | additions, clean git |
| warning | `#ffc864` | warnings, dirty git |
| error | `#ff6464` | errors, deletions |
| header_icon | `#78d2e6` | agent header icon, types |
| header_name | `#bed2eb` | model name, paths |
| file_link | `#b4c8ff` | clickable file paths |

## Adding a tool

Add a renderer function to `scripts/generate.py`, a writer to
`dist/<tool>/`, and an `install_<tool>` function to `scripts/install.sh`.
Everything reads from the same `C`/`A` dicts, so a new tool inherits the whole
palette for free.
