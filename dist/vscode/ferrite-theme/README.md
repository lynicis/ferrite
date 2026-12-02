# Ferrite

<img src="https://raw.githubusercontent.com/lynicis/ferrite/main/assets/icon.png" width="96" alt="Ferrite icon">

A neutral grey-on-black theme for VS Code and VSCodium. Color is not
decorative: it appears for git state, diagnostics, the agent, and almost nothing
else. Everything you read is ink; everything you act on is a signal.

![Ferrite dark](https://raw.githubusercontent.com/lynicis/ferrite/main/assets/screenshots/ferrite-dark.png)

![Ferrite light](https://raw.githubusercontent.com/lynicis/ferrite/main/assets/screenshots/ferrite-light.png)

Two variants ship in one extension:

**Ferrite**: black canvas (`#000000`), flat grey ink.

**Ferrite Light**: paper canvas (`#f7f7f7`),
the same hues darkened to clear 4.5:1 contrast.

## Palette

| Role | Ferrite | Ferrite Light |
| --- | --- | --- |
| Canvas | `#000000` | `#f7f7f7` |
| Surface | `#121212` | `#ffffff` |
| Ink | `#dcdcdc` | `#1a1a1a` |
| Accent | `#ba8bff` | `#5a10c6` |
| Git modified | `#ffc107` | `#8f6b00` |
| Error | `#ff5050` | `#da0b0b` |

## Install

Search for **Ferrite** in the Extensions view, or install from a terminal:

```sh
# VS Code
code --install-extension lynicis.ferrite-theme

# VSCodium, code-server, Gitpod (Open VSX)
codium --install-extension lynicis.ferrite-theme
```

Then run **Preferences: Color Theme** and pick **Ferrite** or
**Ferrite Light**.

While enabled, the extension prefers `OpenMono Nerd`, then `Hack Nerd Font Mono`
if installed, even when another color theme is selected. An explicit
`editor.fontFamily` overrides this default.

## Design rules

- The canvas is pure black in the dark variant; panels sit one step above it.
- Chroma is rationed. Purple is the cursor and keywords, green is success and
  functions, red is errors, amber is queued work, blue is links and types.
- No decorative gradients, no saturated fills, no colored panel backgrounds.

## Also available for

Ghostty, oh-my-pi, jcode, Starship, Neovim, fzf, btop, gitui and jj. All of
them are generated from the same `palette.json`.

Source, issues and the generator: <https://github.com/lynicis/ferrite>.

## License

MIT
