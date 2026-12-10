# Ferrite

![Ferrite logo: the letters Fe in grey on a black square, with the atomic number 26 in the corner](https://raw.githubusercontent.com/lynicis/ferrite/main/assets/icon.png)

A neutral grey-on-black theme for VS Code, Zed, and the terminal tools you code
in. One palette, generated into all of them.

**Status:** v0.1.1, actively maintained. The palette still moves as the tools it
mirrors change. MIT licensed.

## Install the editor theme

```bash
code --install-extension lynicis.ferrite-theme     # VS Code Marketplace
codium --install-extension lynicis.ferrite-theme   # Open VSX: VSCodium, code-server, Gitpod
```

Then choose **Ferrite** or **Ferrite Light** in *Preferences: Color Theme*. In
Zed, search the extension gallery for **Ferrite** and pick it from the theme
picker.

Both extensions are one package holding a manifest and two JSON themes: no
runtime code and no network access.

## Why this palette

Ferrite is built around three constraints, and they are the whole argument:

- **No panel fills.** Messages, tool rows and the status line sit on the
  terminal background instead of a raised box. The palette marks those fills as
  `terminal` so each tool inherits your terminal, and oh-my-pi receives `""`.
- **No colour cast.** The four neutrals (`#dcdcdc`, `#afafaf`, `#8c8c8c`,
  `#505050`) have equal RGB channels. A tinted grey reads as someone's theme; a
  grey ramp reads as the terminal.
- **Colour is rationed.** Six signal roles cover the user, the agent, git state,
  diagnostics and accent. A prompt whose username and path are both blue spends
  attention on things that never change.

The obvious alternatives are honest about their strengths: Catppuccin and base16
cover far more applications than the eleven targets here, and they ship softer
tints and filled panels if that is the look you want. Ferrite is the narrower
bet: fewer tools, harder edges, and colour reserved for state.

These values were sampled from a live jcode session captured through a pty, then
cross-checked against the `rgb(...)` literals in
`crates/jcode-tui-style/src/palette_literals.rs` in the jcode source. jcode is a
terminal coding agent; oh-my-pi (`omp`) is the same idea with a configurable
composer. If you run either one, this palette is the one measured from its TUI
rather than approximated by eye.

## The rest of the toolchain

```bash
git clone https://github.com/lynicis/ferrite.git
cd ferrite
make                      # regenerate dist/ from palette.json
./scripts/install.sh all  # or: ./scripts/install.sh ghostty zed
```

Needs `python3` and `bash`; `make` uses only the Python standard library. Every
config file the installer edits is copied first to
`<file>.ferrite-backup-<timestamp>`, and re-running is safe.

Targets: Ghostty, cmux, oh-my-pi, jcode, Starship, Neovim, fzf, btop, gitui,
jj, VS Code / VSCodium, Zed. Exact paths, activation per tool, verification
commands and the three traps worth knowing are in [docs/install.md](docs/install.md).

## The palette

Canvas `#000000`, panel `#121212`, selection `#2e2e2e`, border `#464646`, then the
grey ramp up to text `#dcdcdc`. Signal roles: user `#8ab4f8`, agent `#81c784`,
accent `#ba8bff`, system `#ff87c8`, success `#64c864`, error `#ff5050`.

![Ferrite dark: a black editor canvas, grey code, and colour only on keywords, strings, types and warnings](https://raw.githubusercontent.com/lynicis/ferrite/main/assets/screenshots/ferrite-dark.png)

![Ferrite light: the same layout on a paper canvas, hues darkened to stay legible](https://raw.githubusercontent.com/lynicis/ferrite/main/assets/screenshots/ferrite-light.png)

All 24 roles, the 16 ANSI slots and the light variant are in
[docs/palette.md](docs/palette.md). `make preview` renders them as a swatch
sheet.

## Why it is generated

A theme that lives in eleven config files rots. Edit one, forget the others, and
the prompt stops matching the terminal, the editor, or the pickers. Ferrite keeps
a single source of truth and generates every artifact from it:

```
palette.json -> scripts/generate.py -> dist/{ghostty,cmux,omp,jcode,starship,nvim,fzf,btop,gitui,jj,vscode,zed}
```

Change one hex value, run `make`, and the whole toolchain moves together. Renaming
the palette is a one-line change: set `name` in `palette.json` and every file,
config key and `colorscheme` name follows. How to edit it, add a tool, or
reconfigure the oh-my-pi status line is in [docs/editing.md](docs/editing.md).

## Font credits

- [OpenMono Nerd](https://openmono.com/) — Ferrite’s preferred monospace font,
  made by [Anomaly](https://anoma.ly/) for OpenCode and based on
  [Iosevka](https://github.com/be5invis/Iosevka), with Nerd Fonts icons.
- [Hack Nerd Font Mono](https://github.com/ryanoasis/nerd-fonts/tree/master/patched-fonts/Hack)
  — Ferrite’s fallback, based on [Hack by Source Foundry](https://github.com/source-foundry/Hack)
  and patched by the [Nerd Fonts project](https://github.com/ryanoasis/nerd-fonts).

## Licence

MIT. See [LICENSE](LICENSE).
