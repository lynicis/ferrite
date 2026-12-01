# Editing Ferrite

## The loop

1. Change values in `palette.json`. Surfaces and ink are under `colors`, terminal
   ANSI slots under `ansi`, and panel behaviour under `fills`.
2. `make`
3. `./scripts/install.sh all`

Do not edit anything in `dist/`. It is generated and will be overwritten.

Renaming the palette is a one-line change: set `name` in `palette.json`, and
every generated file, config key and `colorscheme` name follows.

## Adding a tool

A new target is a renderer plus an installer function.

1. Add a renderer to `scripts/generate.py`, or a module beside it the way
   `scripts/vscode_theme.py` and `scripts/zed_theme.py` sit. Write to
   `dist/<tool>/`.
2. Add an `install_<tool>` function to `scripts/install.sh` and a case in the
   target loop.
3. Add it to `all` if it should install by default.

Every renderer reads from the same `C` and `A` dicts, so a new tool inherits the
palette without restating a single hex value.

## oh-my-pi status line

oh-my-pi's default composer draws a framed or filled status bar. Ferrite strips
that back to jcode's layout: one plain right-aligned row, space-separated groups,
no separators, no fill, no hook banner.

`scripts/generate.py` writes `dist/omp/statusline.json` and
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

To change the fact order, edit `rightSegments` in `scripts/generate.py`, then
re-run `make && ./scripts/install.sh omp`.

## Packaging

```bash
make vsix     # build dist/vscode/ferrite-theme/ferrite-theme-<version>.vsix
make release  # zip dist/ and stamp it with the version in VERSION
```

`make vsix` needs Node, because it shells out to `npx @vscode/vsce`.
