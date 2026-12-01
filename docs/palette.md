# The Ferrite palette

Every value here lives in [`palette.json`](../palette.json). That file is the
source of truth; the tables below are a view of it, and the generated themes in
`dist/` are another.

## Surfaces

| Role | Hex | Used for |
| --- | --- | --- |
| canvas | `#000000` | terminal background, editor background |
| surface | `#121212` | raised panels, status line fill |
| surface_alt | `#1a1a1a` | cursor line, floats |
| overlay | `#2e2e2e` | selection |
| border | `#464646` | borders and rules |
| border_muted | `#2b2b2b` | divider lines |

Panel fills are the exception, not the rule: the `fills` block in `palette.json`
marks message and tool backgrounds as `terminal`, so they inherit whatever the
terminal paints instead of adding a second grey.

## Ink

| Role | Hex | Used for |
| --- | --- | --- |
| text | `#dcdcdc` | primary text |
| text_muted | `#afafaf` | labels, paths |
| text_dim | `#8c8c8c` | comments, tool output, change ids |
| text_faint | `#505050` | line numbers, hints |

The four neutrals have equal RGB channels. That is deliberate: a tinted grey
reads as someone's theme, and a grey ramp with no colour cast reads as the
terminal.

## Signal

Colour means something, so it is rationed.

| Role | Hex | Used for |
| --- | --- | --- |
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

## ANSI

The 16 terminal slots are derived from the roles above so that CLI output and
syntax highlighting agree.

| Slot | Hex | Slot | Hex |
| --- | --- | --- | --- |
| black | `#3a3a3a` | bright_black | `#8c8c8c` |
| red | `#ff5050` | bright_red | `#ff7a7a` |
| green | `#81c784` | bright_green | `#9fe3a2` |
| yellow | `#ffc864` | bright_yellow | `#ffd88a` |
| blue | `#8ab4f8` | bright_blue | `#a9c8ff` |
| magenta | `#ba8bff` | bright_magenta | `#d2b2ff` |
| cyan | `#6ed2ff` | bright_cyan | `#a5e6ff` |
| white | `#afafaf` | bright_white | `#dcdcdc` |

## Light variant

`Ferrite Light` keeps the hues and darkens them for a `#f7f7f7` canvas, the same
way jcode adapts for light terminals. It ships alongside the dark theme in the
VS Code and Zed extensions, and as separate Ghostty and oh-my-pi files.

## Preview

```bash
make preview     # writes docs/preview.html, a swatch sheet for both ramps
```
