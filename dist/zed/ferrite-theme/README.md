# Ferrite

<img src="https://raw.githubusercontent.com/lynicis/ferrite/main/assets/icon.png" width="96" alt="Ferrite icon">

A neutral grey-on-black theme family for Zed. Color is not decorative: it
appears for git state, diagnostics, the agent, and almost nothing else.

![Ferrite dark](https://raw.githubusercontent.com/lynicis/ferrite/main/assets/screenshots/ferrite-dark.png)

![Ferrite light](https://raw.githubusercontent.com/lynicis/ferrite/main/assets/screenshots/ferrite-light.png)

Two variants ship in one theme family:

**Ferrite**: black canvas (`#000000`), flat grey ink, fills left transparent
to match a fill-less terminal.

**Ferrite Light**: paper canvas (`#f7f7f7`), the same hues darkened to stay
legible on white.

## Install

The theme is available in Zed's extension registry. Open the Extensions view
(`cmd-shift-x` / `ctrl-shift-x`), search for **Ferrite**, and install it.
Then open the theme picker and choose **Ferrite** or **Ferrite Light**.

To install the file by hand instead, copy `themes/ferrite.json` into
`~/.config/zed/themes/` and set `"theme": "Ferrite"` in your Zed settings.

## Palette

| Role | Hex | Used for |
| --- | --- | --- |
| canvas | `#000000` | editor and panel background |
| surface | `#121212` | raised panels, status bar |
| overlay | `#2e2e2e` | selection |
| text | `#dcdcdc` | primary ink |
| text_muted | `#afafaf` | labels, paths |
| text_dim | `#8c8c8c` | comments, tool output |
| accent | `#ba8bff` | keywords, cursor |
| user | `#8ab4f8` | user accent |
| ai | `#81c784` | functions, strings |
| info | `#8cb4ff` | types, namespace |
| queued | `#ffc107` | constants, modified |
| success | `#64c864` | additions, clean git |
| error | `#ff5050` | errors, deletions |

## Design rules

- The canvas is pure black in the dark variant; raised panels sit one step above.
- Chroma is rationed. Purple is the cursor and keywords, green is success and
  functions, cyan is types and numbers, pink is operators, and almost everything
  else is a flat grey ramp with equal RGB channels and no color cast.
- Syntax roles map to the same palette as the Ferrite themes for Neovim and
  VS Code, so every editor in the toolchain reads the same way.

## Generated

This theme is generated from a single `palette.json` by
[github.com/lynicis/ferrite](https://github.com/lynicis/ferrite). Do not edit
`themes/ferrite.json` by hand; change the palette and regenerate.
