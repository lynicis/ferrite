# Installing Ferrite

## Editor extensions

The VS Code and Zed themes need no clone. Both are published.

```bash
# VS Code Marketplace
code --install-extension lynicis.ferrite-theme

# Open VSX (VSCodium, code-server, Gitpod)
codium --install-extension lynicis.ferrite-theme
```

In VS Code or VSCodium, pick **Ferrite** or **Ferrite Light** in
*Preferences: Color Theme*. In Zed, search the extension gallery for **Ferrite**,
then choose the theme in the theme picker.

Both extensions are a single package containing both variants: a manifest and
two JSON themes, with no runtime code and no network access.

## The terminal toolchain

```bash
git clone https://github.com/lynicis/ferrite.git
cd ferrite
make                      # regenerate dist/ from palette.json
./scripts/install.sh all  # or: ./scripts/install.sh ghostty zed
```

`make` needs Python 3 and nothing else; `scripts/generate.py` uses only the
standard library. The installer needs `bash` and `python3`. Missing tools do not
abort the run: where a tool has a CLI the installer checks for it first, and
otherwise it writes the file for whenever you install that tool.

## What lands where

| Tool | Path | Activation |
| --- | --- | --- |
| Ghostty | `~/.config/ghostty/themes/ferrite` (+ `ferrite-light`) | `theme = ferrite` in the config Ghostty reads |
| cmux | `dist/cmux/cmux.json` (app chrome) + the Ghostty Ferrite theme (terminal) | Merge its settings into `~/.config/cmux/cmux.json`; select Ferrite with `cmux themes` |
| oh-my-pi | `~/.omp/agent/themes/ferrite{,-light}.json` + `dist/omp/statusline.json` | applied through `omp config set` |
| jcode | `[display.colors]` in `~/.jcode/config.toml` | live, or next launch |
| Starship | `~/.config/starship.toml` | next prompt |
| Neovim | `~/.config/nvim/colors/ferrite.lua` | LazyVim picks it up through `lua/plugins/ferrite.lua` |
| fzf | `~/.config/ferrite/fzf.sh`, sourced from `.zshrc` | new shell |
| btop | `~/.config/btop/themes/ferrite.theme` | `color_theme = "ferrite"` in `btop.conf` |
| gitui | `~/.config/gitui/theme.ron` | loaded at startup |
| jj | `[colors]` block in `~/.config/jj/config.toml` | next `jj` command |
| VS Code / VSCodium | `~/.vscode-oss/extensions/ferrite-theme-<version>` | `workbench.colorTheme` set to `Ferrite` |
| Zed | `~/.config/zed/themes/ferrite.json` | `"theme": "Ferrite"` in `~/.config/zed/settings.json` |


cmux uses Ghostty theme files for terminal colors, so install Ferrite for
Ghostty and select it in cmux with `cmux themes`. The generated
`dist/cmux/cmux.json` supplies matching app-chrome colors. Merge its keys into
`~/.config/cmux/cmux.json`; do not replace an existing config file with this
partial overlay. cmux reloads the JSON settings on save.
The editor targets only touch extension directories that already exist, so a
machine with neither VS Code nor VSCodium gets no editor files. Use the
extension route above instead.

## Fonts

Ferrite prefers **OpenMono Nerd**, then **Hack Nerd Font Mono**. Install either
font separately. OpenMono Nerd has regular, italic, bold, and bold italic
faces; the editor and terminal select them from the same family.

- **Ghostty:** The installer sets the font stack only if there is no existing
  `font-family` setting or included config file.
- **VS Code / VSCodium:** The extension supplies an editor default, which also
  applies with other color themes while the extension is enabled. An explicit
  `editor.fontFamily` still wins.
- **Zed:** The color theme cannot set fonts. Set `buffer_font_family` in
  `settings.json` to the installed family you prefer.

## Backups and re-running

Config files the installer edits are copied beside themselves as
`<file>.ferrite-backup-<timestamp>`. Theme files it drops into a tool's own
config directory are replaced in place, without a backup.

Re-running is safe. The blocks it adds to the Ghostty config and `.zshrc` are
marked and inserted once, an existing Ghostty `theme =` line is replaced rather
than duplicated, and the jcode and jj tables are replaced wholesale because both
tools error on duplicate keys.

## Confirm it applied

A theme file on disk does not prove a tool is themed. These check what the tool
actually resolved:

```bash
ghostty +show-config | grep -i background
omp config get theme.dark
nvim --headless "+lua print(vim.g.colors_name)" +q
starship prompt | cat -v | grep 38
jj --color always log        # run inside a scratch repo
```

For VS Code, VSCodium, Zed, gitui and btop there is no such command; open the
theme picker, or for btop check that `btop.conf` carries
`color_theme = "ferrite"`.

## Traps

- **Ghostty on macOS reads
  `~/Library/Application Support/com.mitchellh.ghostty/config.ghostty`**, not
  `~/.config/ghostty/config`. Writing the XDG path silently does nothing. The
  installer prefers whichever file already exists.
- **gitui rejects bare `Rgb` tuples** such as `Some((186, 139, 255))`, and any
  unknown key (for example `line_break`, a symbol rather than a colour). It then
  falls back to its default theme without printing an error. Use
  `Some(Rgb(r, g, b))` and only real colour keys.
- **jj matches colour keys against the full label path** (`"log commit change_id"`,
  not `"change_id"`) and hard-errors on duplicate keys, so the installer replaces
  a marked block instead of appending.
- **Zed reads `~/.config/zed` on macOS too**, and its settings file is JSONC, so
  the installer edits the `theme` key textually and leaves comments intact. Same
  for the VS Code `settings.json`.

## Tools without a Ferrite target

`bat`, `delta`, `lazygit`, `tmux`, `helix`, `yazi` and `zellij` have no target
yet. Open an issue if one of them is in your daily loop.

## Publishing the extensions

```bash
VSCE_PAT=... OVSX_PAT=... make publish
```

`VSCE_PAT` is an Azure DevOps token with the Marketplace **Manage** scope;
`OVSX_PAT` is an open-vsx.org access token. Either may be omitted to publish to
one registry only when publishing locally.

Publishing a GitHub release also runs `.github/workflows/publish.yml`.
The workflow uses the repository’s configured Open VSX trusted publisher,
so it does not need an `OVSX_PAT` secret. It publishes to the VS Code
Marketplace only if the `VSCE_PAT` repository secret is set.
