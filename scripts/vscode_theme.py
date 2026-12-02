#!/usr/bin/env python3
"""Render the VS Code / VSCodium color theme files.

Split out from generate.py because a VS Code theme is a workbench contract with
a few hundred keys, not a five-line config. Keeping it in its own module means
the workbench map can grow without making the rest of the generator unreadable.

The theme is emitted twice: a dark variant from palette.json and a light variant
derived by the same rules the terminal themes use.
"""  # noqa: EXE001

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
REPO_URL = "https://github.com/lynicis/ferrite"
RAW_URL = "https://raw.githubusercontent.com/lynicis/ferrite/main"


def _theme_name(name: str) -> str:
    return f"{name[0].upper()}{name[1:]}"


def build(
    colors: dict[str, str], ansi: dict[str, str], name: str, *, light: bool
) -> dict:
    """A complete VS Code theme document for one variant.

    `name` is the display label as user sees it in the color-theme picker; the
    caller supplies "Ferrite" and "Ferrite Light" rather than deriving it, so the
    label always matches the manifest entry exactly.
    """
    c = colors
    a = ansi

    # Workbench: the editor is the canvas, panels sit a step above it, and
    # selection is the neutral overlay. Nothing else carries chroma except git
    # state, diagnostics and the terminal palette.
    workbench = {
        "foreground": c["text"],
        "descriptionForeground": c["text_dim"],
        "errorForeground": c["error"],
        "focusBorder": c["border"],
        "contrastBorder": c["border_muted"],
        "editor.background": c["canvas"],
        "editor.foreground": c["text"],
        "editorLineNumber.foreground": c["text_faint"],
        "editorLineNumber.activeForeground": c["text_dim"],
        "editorCursor.foreground": c["accent"],
        "editor.selectionBackground": c["overlay"],
        "editor.inactiveSelectionBackground": c["surface_alt"],
        "editor.selectionHighlightBackground": c["surface_alt"],
        "editor.wordHighlightBackground": c["surface_alt"],
        "editor.wordHighlightStrongBackground": c["overlay"],
        "editor.findMatchBackground": c["queued"],
        "editor.findMatchHighlightBackground": c["surface_alt"],
        "editor.findRangeHighlightBackground": c["surface"],
        "editor.hoverHighlightBackground": c["surface_alt"],
        "editor.lineHighlightBackground": c["surface"],
        "editor.lineHighlightBorder": c["border_muted"],
        "editor.rangeHighlightBackground": c["surface"],
        "editorWhitespace.foreground": c["border_muted"],
        "editorIndentGuide.background1": c["border_muted"],
        "editorIndentGuide.activeBackground1": c["border"],
        "editorRuler.foreground": c["border_muted"],
        "editorBracketMatch.background": c["surface_alt"],
        "editorBracketMatch.border": c["border"],
        "editorGutter.background": c["canvas"],
        "editorGutter.modifiedBackground": c["queued"],
        "editorGutter.addedBackground": c["success"],
        "editorGutter.deletedBackground": c["error"],
        "editorOverviewRuler.border": c["border_muted"],
        "editorError.foreground": c["error"],
        "editorWarning.foreground": c["warning"],
        "editorInfo.foreground": c["info"],
        "editorHint.foreground": c["text_dim"],
        "editorLink.activeForeground": c["file_link"],
        "editorCodeLens.foreground": c["text_dim"],
        "editorLightBulb.foreground": c["queued"],
        "editorLightBulbAutoFix.foreground": c["success"],
        "editorStickyScroll.background": c["surface"],
        "editorStickyScrollHover.background": c["surface_alt"],
        "editorWidget.background": c["surface"],
        "editorWidget.border": c["border"],
        "editorSuggestWidget.background": c["surface"],
        "editorSuggestWidget.border": c["border"],
        "editorSuggestWidget.foreground": c["text"],
        "editorSuggestWidget.selectedBackground": c["overlay"],
        "editorSuggestWidget.highlightForeground": c["accent"],
        "editorHoverWidget.background": c["surface"],
        "editorHoverWidget.border": c["border"],
        "editorBracketHighlight.foreground1": c["user"],
        "editorBracketHighlight.foreground2": c["ai"],
        "editorBracketHighlight.foreground3": c["system"],
        "editorBracketHighlight.foreground4": c["queued"],
        "editorBracketHighlight.foreground5": c["asap"],
        "editorBracketHighlight.foreground6": c["accent"],
        "diffEditor.insertedTextBackground": c["success"] + "22",
        "diffEditor.removedTextBackground": c["error"] + "22",
        "diffEditor.insertedLineBackground": c["success"] + "18",
        "diffEditor.removedLineBackground": c["error"] + "18",
        "activityBar.background": c["canvas"],
        "activityBar.foreground": c["text"],
        "activityBar.inactiveForeground": c["text_dim"],
        "activityBar.border": c["border_muted"],
        "activityBarBadge.background": c["accent"],
        "activityBarBadge.foreground": c["canvas"],
        "activityBar.activeBorder": c["accent"],
        "sideBar.background": c["canvas"],
        "sideBar.foreground": c["text_muted"],
        "sideBar.border": c["border_muted"],
        "sideBarTitle.foreground": c["text"],
        "sideBarSectionHeader.background": c["canvas"],
        "sideBarSectionHeader.foreground": c["text_muted"],
        "sideBarSectionHeader.border": c["border_muted"],
        "list.activeSelectionBackground": c["overlay"],
        "list.activeSelectionForeground": c["text"],
        "list.inactiveSelectionBackground": c["surface_alt"],
        "list.hoverBackground": c["surface"],
        "list.focusBackground": c["overlay"],
        "list.highlightForeground": c["accent"],
        "list.errorForeground": c["error"],
        "list.warningForeground": c["warning"],
        "list.deemphasizedForeground": c["text_dim"],
        "statusBar.background": c["surface"],
        "statusBar.foreground": c["text_muted"],
        "statusBar.border": c["border_muted"],
        "statusBar.noFolderBackground": c["surface"],
        "statusBar.debuggingBackground": c["queued"],
        "statusBar.debuggingForeground": c["canvas"],
        "statusBarItem.hoverBackground": c["overlay"],
        "statusBarItem.remoteBackground": c["accent"],
        "statusBarItem.remoteForeground": c["canvas"],
        "titleBar.activeBackground": c["canvas"],
        "titleBar.activeForeground": c["text"],
        "titleBar.inactiveBackground": c["canvas"],
        "titleBar.inactiveForeground": c["text_dim"],
        "titleBar.border": c["border_muted"],
        "tab.activeBackground": c["canvas"],
        "tab.activeForeground": c["text"],
        "tab.activeBorder": c["accent"],
        "tab.activeBorderTop": "transparent",
        "tab.inactiveBackground": c["canvas"],
        "tab.inactiveForeground": c["text_dim"],
        "tab.border": c["border_muted"],
        "tab.hoverBackground": c["surface"],
        "tab.unfocusedActiveForeground": c["text_muted"],
        "editorGroupHeader.tabsBackground": c["canvas"],
        "editorGroupHeader.border": c["border_muted"],
        "editorGroup.border": c["border_muted"],
        "editorGroup.dropBackground": c["overlay"],
        "panel.background": c["canvas"],
        "panel.border": c["border_muted"],
        "panelTitle.activeForeground": c["text"],
        "panelTitle.inactiveForeground": c["text_dim"],
        "panelTitle.activeBorder": c["accent"],
        "terminal.background": c["canvas"],
        "terminal.foreground": c["text"],
        "terminal.ansiBlack": a["black"],
        "terminal.ansiRed": a["red"],
        "terminal.ansiGreen": a["green"],
        "terminal.ansiYellow": a["yellow"],
        "terminal.ansiBlue": a["blue"],
        "terminal.ansiMagenta": a["magenta"],
        "terminal.ansiCyan": a["cyan"],
        "terminal.ansiWhite": a["white"],
        "terminal.ansiBrightBlack": a["bright_black"],
        "terminal.ansiBrightRed": a["bright_red"],
        "terminal.ansiBrightGreen": a["bright_green"],
        "terminal.ansiBrightYellow": a["bright_yellow"],
        "terminal.ansiBrightBlue": a["bright_blue"],
        "terminal.ansiBrightMagenta": a["bright_magenta"],
        "terminal.ansiBrightCyan": a["bright_cyan"],
        "terminal.ansiBrightWhite": a["bright_white"],
        "terminalCursor.foreground": c["accent"],
        "terminal.selectionBackground": c["overlay"],
        "button.background": c["accent"],
        "button.foreground": c["canvas"],
        "button.hoverBackground": c["accent"],
        "button.secondaryBackground": c["surface_alt"],
        "button.secondaryForeground": c["text"],
        "badge.background": c["overlay"],
        "badge.foreground": c["text"],
        "progressBar.background": c["accent"],
        "input.background": c["surface"],
        "input.foreground": c["text"],
        "input.border": c["border"],
        "input.placeholderForeground": c["text_dim"],
        "inputOption.activeBorder": c["accent"],
        "inputValidation.errorBorder": c["error"],
        "inputValidation.warningBorder": c["warning"],
        "dropdown.background": c["surface"],
        "dropdown.border": c["border"],
        "dropdown.foreground": c["text"],
        "quickInput.background": c["surface"],
        "quickInput.foreground": c["text"],
        "quickInputList.focusBackground": c["overlay"],
        "pickerGroup.foreground": c["text_dim"],
        "pickerGroup.border": c["border"],
        "menu.background": c["surface"],
        "menu.foreground": c["text"],
        "menu.border": c["border"],
        "menu.selectionBackground": c["overlay"],
        "menu.separatorBackground": c["border_muted"],
        "scrollbar.shadow": c["canvas"],
        "scrollbarSlider.background": c["border_muted"],
        "scrollbarSlider.hoverBackground": c["border"],
        "scrollbarSlider.activeBackground": c["text_dim"],
        "gitDecoration.addedResourceForeground": c["success"],
        "gitDecoration.modifiedResourceForeground": c["queued"],
        "gitDecoration.deletedResourceForeground": c["error"],
        "gitDecoration.renamedResourceForeground": c["asap"],
        "gitDecoration.untrackedResourceForeground": c["text_muted"],
        "gitDecoration.ignoredResourceForeground": c["text_faint"],
        "gitDecoration.conflictingResourceForeground": c["error"],
        "notifications.background": c["surface"],
        "notifications.border": c["border"],
        "notificationCenterHeader.background": c["surface_alt"],
        "notificationsErrorIcon.foreground": c["error"],
        "notificationsWarningIcon.foreground": c["warning"],
        "notificationsInfoIcon.foreground": c["info"],
        "minimap.background": c["canvas"],
        "breadcrumb.foreground": c["text_dim"],
        "breadcrumb.focusForeground": c["text"],
        "breadcrumb.activeSelectionForeground": c["text"],
        "symbolIcon.classForeground": c["queued"],
        "symbolIcon.functionForeground": c["ai"],
        "symbolIcon.variableForeground": c["text"],
        "symbolIcon.constantForeground": c["queued"],
        "symbolIcon.enumeratorForeground": c["asap"],
        "symbolIcon.interfaceForeground": c["asap"],
        "symbolIcon.keywordForeground": c["accent"],
        "symbolIcon.stringForeground": c["ai"],
        "symbolIcon.namespaceForeground": c["info"],
        "welcomePage.background": c["canvas"],
        "walkThrough.embeddedEditorBackground": c["canvas"],
        "debugToolBar.background": c["surface"],
        "editorGutter.foldingControlForeground": c["text_dim"],
        "peekView.border": c["border"],
        "peekViewEditor.background": c["surface"],
        "peekViewResult.background": c["surface"],
        "peekViewResult.selectionBackground": c["overlay"],
        "peekViewTitle.background": c["surface_alt"],
    }

    def token(scope: list[str], color: str, style: str = "") -> dict:
        entry: dict = {"scope": scope, "settings": {"foreground": color}}
        if style:
            entry["settings"]["fontStyle"] = style
        return entry

    token_colors = [
        token(["comment", "punctuation.definition.comment"], c["text_dim"], "italic"),
        token(["string", "string.quoted", "punctuation.definition.string"], c["ai"]),
        token(["string.regexp"], c["system"]),
        token(["constant.numeric", "constant.language.boolean"], c["asap"]),
        token(["constant", "constant.character", "constant.other.symbol"], c["queued"]),
        token(["keyword", "keyword.control", "storage", "storage.type"], c["accent"]),
        token(["keyword.operator"], c["system"]),
        token(
            ["entity.name.function", "support.function", "meta.function-call"], c["ai"]
        ),
        token(
            ["entity.name.type", "entity.name.class", "support.type", "support.class"],
            c["header_icon"],
        ),
        token(["variable", "variable.other", "variable.parameter"], c["text"]),
        token(["variable.language", "variable.language.this"], c["system"]),
        token(["entity.name.tag", "punctuation.definition.tag"], c["accent"]),
        token(["entity.other.attribute-name"], c["header_name"]),
        token(["punctuation", "meta.brace", "punctuation.separator"], c["text_muted"]),
        token(["invalid", "invalid.illegal"], c["error"], "underline"),
        token(["markup.heading", "entity.name.section"], c["accent"], "bold"),
        token(["markup.bold"], c["text"], "bold"),
        token(["markup.italic"], c["text"], "italic"),
        token(
            ["markup.underline.link", "string.other.link"], c["file_link"], "underline"
        ),
        token(["markup.inline.raw", "markup.fenced_code.block"], c["ai"]),
        token(["markup.inserted"], c["success"]),
        token(["markup.deleted"], c["error"]),
        token(["markup.changed"], c["queued"]),
        token(["meta.diff.header"], c["text_muted"]),
        token(["support.constant", "support.variable"], c["queued"]),
        token(["namespace", "entity.name.namespace"], c["info"]),
        token(["meta.object-literal.key", "support.type.property-name"], c["text"]),
        token(
            [
                "punctuation.definition.decorator",
                "meta.decorator",
                "entity.name.function.decorator",
            ],
            c["queued"],
        ),
    ]

    return {
        "name": name,
        "type": "light" if light else "dark",
        "semanticHighlighting": True,
        "colors": workbench,
        "tokenColors": token_colors,
        "semanticTokenColors": {
            "variable.readonly": c["queued"],
            "function": c["ai"],
            "class": c["header_icon"],
            "interface": c["header_icon"],
            "type": c["header_icon"],
            "enumMember": c["queued"],
            "namespace": c["info"],
            "parameter": c["text"],
            "property": c["text"],
            "keyword": c["accent"],
        },
    }


def write_extension(
    out: Path,
    name: str,
    slug: str,
    dark: dict,
    light: dict,
    version: str | None = None,
    *,
    font_families: list[str],
) -> None:
    """Write a loadable VS Code extension: themes plus manifest."""
    font_stack = ", ".join(map(json.dumps, font_families))
    theme_name = _theme_name(name)
    ext = out / f"{slug}-theme"
    (ext / "themes").mkdir(parents=True, exist_ok=True)
    if version is None:
        version = (ROOT / "VERSION").read_text().strip()

    (ext / "themes" / f"{slug}-color-theme.json").write_text(
        json.dumps(dark, indent=2) + "\n"
    )
    (ext / "themes" / f"{slug}-light-color-theme.json").write_text(
        json.dumps(light, indent=2) + "\n"
    )

    manifest = {
        "name": f"{slug}-theme",
        "displayName": theme_name,
        "description": "A neutral grey-on-black theme with color reserved for meaning. Dark and light variants.",
        "version": version,
        "publisher": "lynicis",
        "license": "MIT",
        "icon": "icon.png",
        "galleryBanner": {
            "color": dark["colors"]["editor.background"],
            "theme": "dark",
        },
        "repository": {
            "type": "git",
            "url": f"{REPO_URL}.git",
        },
        "bugs": {"url": f"{REPO_URL}/issues"},
        "homepage": f"{REPO_URL}#readme",
        "engines": {"vscode": "^1.70.0"},
        "categories": ["Themes"],
        "keywords": [
            "theme",
            "color-theme",
            "dark",
            "light",
            "neutral",
            "grey",
            "minimal",
            "monochrome",
            "ferrite",
        ],
        "contributes": {
            "configurationDefaults": {
                "editor.fontFamily": f"{font_stack}, monospace",
            },
            "themes": [
                {
                    "label": f"{theme_name}",
                    "uiTheme": "vs-dark",
                    "path": f"./themes/{slug}-color-theme.json",
                },
                {
                    "label": f"{theme_name} Light",
                    "uiTheme": "vs",
                    "path": f"./themes/{slug}-light-color-theme.json",
                },
            ],
        },
    }
    (ext / "package.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (ext / ".vscodeignore").write_text("*.vsix\n.vscodeignore\n")

    # Marketplace listings need a 128x128 PNG icon and a license file inside the
    # package. Both live in assets/ as sources so `make` can rebuild dist/.
    icon = ASSETS / "icon.png"
    if not icon.exists():
        raise FileNotFoundError(f"missing extension icon: {icon}")
    shutil.copy2(icon, ext / "icon.png")
    shutil.copy2(ROOT / "LICENSE", ext / "LICENSE")

    # Screenshots are optional source assets. Copy the ones that exist and only
    # reference them in the README, so a fresh checkout without screenshots still
    # produces a valid package.
    screenshots = sorted((ASSETS / "screenshots").glob("*.png"))
    if screenshots:
        (ext / "images").mkdir(exist_ok=True)
        for shot in screenshots:
            shutil.copy2(shot, ext / "images" / shot.name)
    shot_block = ""
    for shot in screenshots:
        label = shot.stem.removeprefix(f"{slug}-").replace("-", " ")
        url = f"{RAW_URL}/assets/screenshots/{shot.name}"
        shot_block += f"\n![{theme_name} {label}]({url})\n"

    colors = dark["colors"]
    light_colors = light["colors"]
    palette_rows = [
        ("Canvas", "editor.background"),
        ("Surface", "editorWidget.background"),
        ("Ink", "editor.foreground"),
        ("Accent", "editorCursor.foreground"),
        ("Git modified", "gitDecoration.modifiedResourceForeground"),
        ("Error", "editorError.foreground"),
    ]
    table = "\n".join(
        f"| {label} | `{colors[key]}` | `{light_colors[key]}` |"
        for label, key in palette_rows
        if key in colors and key in light_colors
    )

    (ext / "README.md").write_text(
        f"""# {theme_name}

<img src="{RAW_URL}/assets/icon.png" width="96" alt="{theme_name} icon">

A neutral grey-on-black theme for VS Code and VSCodium. Color is not
decorative: it appears for git state, diagnostics, the agent, and almost nothing
else. Everything you read is ink; everything you act on is a signal.
{shot_block}
Two variants ship in one extension:

**{theme_name}**: black canvas (`{colors["editor.background"]}`), flat grey ink.

**{theme_name} Light**: paper canvas (`{light_colors["editor.background"]}`),
the same hues darkened to clear 4.5:1 contrast.

## Palette

| Role | {theme_name} | {theme_name} Light |
| --- | --- | --- |
{table}

## Install

Search for **{theme_name}** in the Extensions view, or install from a terminal:

```sh
# VS Code
code --install-extension lynicis.{slug}-theme

# VSCodium, code-server, Gitpod (Open VSX)
codium --install-extension lynicis.{slug}-theme
```

Then run **Preferences: Color Theme** and pick **{theme_name}** or
**{theme_name} Light**.

While enabled, the extension prefers {", then ".join(f"`{font}`" for font in font_families)}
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

Source, issues and the generator: <{REPO_URL}>.

## License

MIT
"""
    )
    (ext / "CHANGELOG.md").write_text(
        "# Changelog\n\n"
        "## 0.1.1\n\n"
        "- Default to OpenMono Nerd, with Hack Nerd Font Mono as a fallback.\n\n"
        "## 0.1.0\n\n"
        "- Initial release: dark and light variants.\n"
    )
