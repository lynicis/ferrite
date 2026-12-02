#!/usr/bin/env python3
"""Render the Zed theme family.

Zed theme files are a family: one JSON document holds both the dark and light
variants, and the `themes[].name` values are what the theme picker shows. Zed
also reads 8-digit `#rrggbbaa` colors, so translucent states (diagnostic
backgrounds, search matches, collaborator selections) stay in one file instead
of inventing opaque approximations.

Split out from generate.py for the same reason as vscode_theme.py: the workbench
map is a long contract, and keeping it separate keeps the generator readable.
"""  # noqa: EXE001

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "https://zed.dev/schema/themes/v0.2.0.json"
REPO_URL = "https://github.com/lynicis/ferrite"
RAW_URL = "https://raw.githubusercontent.com/lynicis/ferrite/main"
AUTHOR = "Emre Sırmalı <lynicis@protonmail.com>"


def _theme_name(name: str) -> str:
    return f"{name[0].upper()}{name[1:]}"


def _alpha(hex_color: str, alpha: str) -> str:
    """Append an alpha channel to a 6-digit palette hex."""
    return f"{hex_color}{alpha}"


def _family_palette(colors: dict[str, str]) -> dict[str, str]:
    """Fill gaps the shared light palette leaves, without touching palette.json."""
    c = dict(colors)
    # `branch_muted` only exists in the dark palette; the light variant has no
    # git-specific branch role, so fall back to the regular muted ink.
    c.setdefault("branch_muted", c["text_muted"])
    return c


def build(
    colors: dict[str, str], ansi: dict[str, str], name: str, *, light: bool
) -> dict:
    """One theme variant (a member of the family)."""
    c = _family_palette(colors)
    a = ansi
    transparent = "#00000000"

    style = {
        "background.appearance": "opaque",
        # Chrome sits on the canvas; raised widgets get a surface step, exactly
        # as the VS Code and nvim targets do. There is no filled status bar:
        # jcode paints status text directly on the terminal background.
        "background": c["canvas"],
        "surface.background": c["surface"],
        "elevated_surface.background": c["surface"],
        "panel.background": c["canvas"],
        "status_bar.background": c["canvas"],
        "title_bar.background": c["canvas"],
        "title_bar.inactive_background": c["canvas"],
        "toolbar.background": c["canvas"],
        "tab_bar.background": c["canvas"],
        "tab.active_background": c["canvas"],
        "tab.inactive_background": c["surface"],
        "border": c["border"],
        "border.variant": c["border_muted"],
        "border.disabled": c["border_muted"],
        "border.focused": c["accent"],
        "border.selected": c["border"],
        "border.transparent": transparent,
        "panel.focused_border": c["accent"],
        "pane.focused_border": c["border"],
        "pane_group.border": c["border_muted"],
        "element.background": c["surface"],
        "element.hover": c["surface_alt"],
        "element.active": c["overlay"],
        "element.selected": c["overlay"],
        "element.disabled": c["surface"],
        "ghost_element.background": transparent,
        "ghost_element.hover": c["surface_alt"],
        "ghost_element.active": c["overlay"],
        "ghost_element.selected": c["overlay"],
        "ghost_element.disabled": transparent,
        "drop_target.background": _alpha(c["accent"], "33"),
        "text": c["text"],
        "text.muted": c["text_muted"],
        "text.placeholder": c["text_dim"],
        "text.disabled": c["text_faint"],
        "text.accent": c["accent"],
        "icon": c["text_muted"],
        "icon.muted": c["text_dim"],
        "icon.disabled": c["text_faint"],
        "icon.placeholder": c["text_dim"],
        "icon.accent": c["accent"],
        "search.match_background": _alpha(c["queued"], "66"),
        "search.active_match_background": _alpha(c["accent"], "66"),
        "scrollbar.thumb.background": _alpha(c["border"], "b3"),
        "scrollbar.thumb.hover_background": c["border"],
        "scrollbar.thumb.border": c["canvas"],
        "scrollbar.track.background": transparent,
        "scrollbar.track.border": c["canvas"],
        "editor.foreground": c["text"],
        "editor.background": c["canvas"],
        "editor.gutter.background": c["canvas"],
        "editor.subheader.background": c["surface"],
        "editor.active_line.background": c["surface"],
        "editor.highlighted_line.background": c["surface_alt"],
        "editor.line_number": c["text_faint"],
        "editor.active_line_number": c["text"],
        "editor.hover_line_number": c["text_muted"],
        "editor.invisible": c["border_muted"],
        "editor.wrap_guide": _alpha(c["border_muted"], "99"),
        "editor.active_wrap_guide": c["border"],
        "editor.indent_guide": c["border_muted"],
        "editor.indent_guide_active": c["border"],
        "editor.document_highlight.read_background": _alpha(c["overlay"], "80"),
        "editor.document_highlight.write_background": c["overlay"],
        "editor.document_highlight.bracket_background": c["overlay"],
        "terminal.background": c["canvas"],
        "terminal.foreground": c["text"],
        "terminal.bright_foreground": c["text"],
        "terminal.dim_foreground": c["text_dim"],
        "terminal.ansi.background": c["canvas"],
        "terminal.ansi.black": a["black"],
        "terminal.ansi.red": a["red"],
        "terminal.ansi.green": a["green"],
        "terminal.ansi.yellow": a["yellow"],
        "terminal.ansi.blue": a["blue"],
        "terminal.ansi.magenta": a["magenta"],
        "terminal.ansi.cyan": a["cyan"],
        "terminal.ansi.white": a["white"],
        "terminal.ansi.bright_black": a["bright_black"],
        "terminal.ansi.bright_red": a["bright_red"],
        "terminal.ansi.bright_green": a["bright_green"],
        "terminal.ansi.bright_yellow": a["bright_yellow"],
        "terminal.ansi.bright_blue": a["bright_blue"],
        "terminal.ansi.bright_magenta": a["bright_magenta"],
        "terminal.ansi.bright_cyan": a["bright_cyan"],
        "terminal.ansi.bright_white": a["bright_white"],
        "link_text.hover": c["file_link"],
        # Git and diagnostics: color is reserved for state, everything else is
        # the neutral ramp. Backgrounds are the same hue at 10%, borders at 20%.
        "version_control.added": c["success"],
        "version_control.modified": c["queued"],
        "version_control.deleted": c["error"],
        "version_control.word_added": _alpha(c["success"], "66"),
        "version_control.word_deleted": _alpha(c["error"], "66"),
        "version_control.conflict_marker.ours": _alpha(c["success"], "1a"),
        "version_control.conflict_marker.theirs": _alpha(c["info"], "1a"),
        "conflict": c["queued"],
        "conflict.background": _alpha(c["queued"], "1a"),
        "conflict.border": _alpha(c["queued"], "33"),
        "created": c["success"],
        "created.background": _alpha(c["success"], "1a"),
        "created.border": _alpha(c["success"], "33"),
        "deleted": c["error"],
        "deleted.background": _alpha(c["error"], "1a"),
        "deleted.border": _alpha(c["error"], "33"),
        "error": c["error"],
        "error.background": _alpha(c["error"], "1a"),
        "error.border": _alpha(c["error"], "33"),
        "hidden": c["text_dim"],
        "hidden.background": _alpha(c["text_dim"], "1a"),
        "hidden.border": c["border_muted"],
        "hint": c["text_dim"],
        "hint.background": _alpha(c["text_dim"], "1a"),
        "hint.border": c["border_muted"],
        "ignored": c["text_dim"],
        "ignored.background": _alpha(c["text_dim"], "1a"),
        "ignored.border": c["border_muted"],
        "info": c["info"],
        "info.background": _alpha(c["info"], "1a"),
        "info.border": _alpha(c["info"], "33"),
        "modified": c["queued"],
        "modified.background": _alpha(c["queued"], "1a"),
        "modified.border": _alpha(c["queued"], "33"),
        "predictive": c["text_faint"],
        "predictive.background": _alpha(c["text_faint"], "1a"),
        "predictive.border": c["border_muted"],
        "renamed": c["info"],
        "renamed.background": _alpha(c["info"], "1a"),
        "renamed.border": _alpha(c["info"], "33"),
        "success": c["success"],
        "success.background": _alpha(c["success"], "1a"),
        "success.border": _alpha(c["success"], "33"),
        "unreachable": c["text_muted"],
        "unreachable.background": _alpha(c["text_muted"], "1a"),
        "unreachable.border": c["border"],
        "warning": c["warning"],
        "warning.background": _alpha(c["warning"], "1a"),
        "warning.border": _alpha(c["warning"], "33"),
        # Zed shows one cursor per collaborator. Ferrite keeps the selection
        # neutral and gives each player an accent cursor.
        "players": [
            {
                "cursor": c["accent"],
                "background": c["accent"],
                "selection": c["overlay"],
            },
            {"cursor": c["user"], "background": c["user"], "selection": c["overlay"]},
            {"cursor": c["ai"], "background": c["ai"], "selection": c["overlay"]},
            {
                "cursor": c["system"],
                "background": c["system"],
                "selection": c["overlay"],
            },
            {"cursor": c["info"], "background": c["info"], "selection": c["overlay"]},
            {"cursor": c["asap"], "background": c["asap"], "selection": c["overlay"]},
            {
                "cursor": c["queued"],
                "background": c["queued"],
                "selection": c["overlay"],
            },
            {
                "cursor": c["success"],
                "background": c["success"],
                "selection": c["overlay"],
            },
        ],
        "accents": [
            c["user"],
            c["ai"],
            c["accent"],
            c["system"],
            c["info"],
            c["asap"],
            c["queued"],
            c["success"],
        ],
    }

    # Syntax follows the same roles as the nvim and VS Code targets: purple
    # keywords, green functions and strings, cyan types and numbers, pink
    # operators, warm constants, and neutral punctuation.
    def s(
        color_key: str, font_style: str | None = None, font_weight: int | None = None
    ) -> dict:
        entry = {"color": c[color_key]}
        if font_style is not None:
            entry["font_style"] = font_style
        if font_weight is not None:
            entry["font_weight"] = font_weight
        return entry

    style["syntax"] = {
        "attribute": s("header_name"),
        "boolean": s("asap"),
        "comment": s("text_dim", "italic"),
        "comment.doc": s("text_dim", "italic"),
        "constant": s("queued"),
        "constructor": s("header_icon"),
        "embedded": s("text"),
        "emphasis": s("text", "italic"),
        "emphasis.strong": s("text", font_weight=700),
        "enum": s("header_icon"),
        "function": s("ai"),
        "function.method": s("ai"),
        "hint": s("text_dim"),
        "keyword": s("accent"),
        "label": s("header_name"),
        "link_text": s("file_link"),
        "link_uri": s("asap"),
        "namespace": s("info"),
        "number": s("asap"),
        "operator": s("system"),
        "predictive": s("text_faint", "italic"),
        "preproc": s("system"),
        "primary": s("text"),
        "property": s("text"),
        "punctuation": s("text_muted"),
        "punctuation.bracket": s("text_muted"),
        "punctuation.delimiter": s("text_muted"),
        "punctuation.list_marker": s("accent"),
        "punctuation.markup": s("accent"),
        "punctuation.special": s("system"),
        "selector": s("header_icon"),
        "selector.pseudo": s("header_name"),
        "string": s("ai"),
        "string.escape": s("system"),
        "string.regex": s("system"),
        "string.special": s("queued"),
        "string.special.symbol": s("queued"),
        "tag": s("accent"),
        "text.literal": s("ai"),
        "title": s("accent", font_weight=700),
        "type": s("header_icon"),
        "variable": s("text"),
        "variable.parameter": s("text"),
        "variable.special": s("system"),
        "variant": s("header_icon"),
        "diff.plus": s("success"),
        "diff.minus": s("error"),
    }

    return {
        "name": name,
        "appearance": "light" if light else "dark",
        "style": style,
    }


def write_extension(
    out: Path,
    name: str,
    slug: str,
    dark: dict,
    light: dict,
    version: str | None = None,
) -> None:
    """Write a loadable Zed extension: theme family, manifest, license, README.

    A Zed theme extension is a directory with an `extension.toml` and a
    `themes/` folder. The family JSON keeps both variants in one document, so
    the picker shows e.g. "Ferrite" and "Ferrite Light". The extension ID must
    end in `-theme` and a license must sit at the extension root for the
    zed-industries/extensions registry to accept it.
    """
    display = _theme_name(name)
    ext = out / f"{slug}-theme"
    (ext / "themes").mkdir(parents=True, exist_ok=True)
    if version is None:
        version = (ROOT / "VERSION").read_text().strip()

    family = {
        "$schema": SCHEMA,
        "name": display,
        "author": "lynicis",
        "themes": [dark, light],
    }
    (ext / "themes" / f"{slug}.json").write_text(json.dumps(family, indent=2) + "\n")

    manifest = [
        f'id = "{slug}-theme"',
        f'name = "{display}"',
        f'version = "{version}"',
        "schema_version = 1",
        f'authors = ["{AUTHOR}"]',
        (
            'description = "A neutral grey-on-black theme with color reserved for '
            'meaning. Dark and light variants."'
        ),
        f'repository = "{REPO_URL}"',
    ]
    (ext / "extension.toml").write_text("\n".join(manifest) + "\n")

    shutil.copy2(ROOT / "LICENSE", ext / "LICENSE")

    screenshots = sorted((ROOT / "assets" / "screenshots").glob("*.png"))
    shot_block = "".join(
        f"\n![{display} {shot.stem.removeprefix(f'{slug}-').replace('-', ' ')}]"
        f"({RAW_URL}/assets/screenshots/{shot.name})\n"
        for shot in screenshots
    )
    dark_bg = dark["style"]["editor.background"]
    light_bg = light["style"]["editor.background"]
    (ext / "README.md").write_text(
        f"""# {display}

<img src="{RAW_URL}/assets/icon.png" width="96" alt="{display} icon">

A neutral grey-on-black theme family for Zed. Color is not decorative: it
appears for git state, diagnostics, the agent, and almost nothing else.
{shot_block}
Two variants ship in one theme family:

**{display}**: black canvas (`{dark_bg}`), flat grey ink, fills left transparent
to match a fill-less terminal.

**{display} Light**: paper canvas (`{light_bg}`), the same hues darkened to stay
legible on white.

## Install

The theme is available in Zed's extension registry. Open the Extensions view
(`cmd-shift-x` / `ctrl-shift-x`), search for **{display}**, and install it.
Then open the theme picker and choose **{display}** or **{display} Light**.

To install the file by hand instead, copy `themes/{slug}.json` into
`~/.config/zed/themes/` and set `"theme": "{display}"` in your Zed settings.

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
[{REPO_URL.removeprefix("https://")}]({REPO_URL}). Do not edit
`themes/{slug}.json` by hand; change the palette and regenerate.
""",
    )
