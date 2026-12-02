#!/usr/bin/env python3
"""Render docs/preview.html: a swatch sheet for the palette."""  # noqa: EXE001

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PALETTE = json.loads((ROOT / "palette.json").read_text())
C = PALETTE["colors"]
A = PALETTE["ansi"]
NAME = PALETTE["name"]
TITLE = NAME[0].upper() + NAME[1:]
MONO = (
    ", ".join(map(json.dumps, PALETTE["font_families"])) + ", ui-monospace, monospace"
)

ORDER = [
    "canvas",
    "surface",
    "surface_alt",
    "overlay",
    "border",
    "border_muted",
    "text",
    "text_muted",
    "text_dim",
    "text_faint",
    "user",
    "ai",
    "accent",
    "system",
    "info",
    "asap",
    "queued",
    "success",
    "warning",
    "error",
    "header_icon",
    "header_name",
    "file_link",
]


def swatches(items: dict[str, str], keys: list[str]) -> str:
    out = []
    for key in keys:
        value = items[key]
        out.append(
            f'<figure class="sw"><div style="background:{value}"></div>'
            f"<figcaption><b>{key}</b><code>{value}</code></figcaption></figure>"
        )
    return "\n".join(out)


ansi_keys = [
    "black",
    "red",
    "green",
    "yellow",
    "blue",
    "magenta",
    "cyan",
    "white",
    "bright_black",
    "bright_red",
    "bright_green",
    "bright_yellow",
    "bright_blue",
    "bright_magenta",
    "bright_cyan",
    "bright_white",
]

html = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE} palette</title>
<style>
  :root {{ color-scheme: dark; --mono: {MONO}; }}
  body {{
    margin: 0; padding: 48px; background: {C["canvas"]}; color: {C["text"]};
    font: 15px/1.6 ui-sans-serif, system-ui, -apple-system, sans-serif;
  }}
  h1 {{ font-size: 28px; letter-spacing: -.02em; margin: 0 0 4px; }}
  p.lede {{ color: {C["text_muted"]}; margin: 0 0 40px; max-width: 60ch; }}
  h2 {{ font-size: 13px; text-transform: uppercase; letter-spacing: .12em;
        color: {C["text_muted"]}; margin: 40px 0 14px; font-weight: 600; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 14px; }}
  .sw {{ margin: 0; background: {C["surface"]}; border: 1px solid {C["border_muted"]}; border-radius: 10px; overflow: hidden; }}
  .sw div {{ height: 64px; }}
  .sw figcaption {{ display: flex; flex-direction: column; gap: 2px; padding: 8px 10px; font-size: 12px; }}
  code {{ font-family: var(--mono); }}
  .sw code {{ color: {C["text_dim"]}; font-size: 11px; }}
  .strip {{ display: flex; border-radius: 10px; overflow: hidden; border: 1px solid {C["border_muted"]}; }}
  .strip div {{ flex: 1; height: 56px; }}
  .demo {{ background: {C["surface"]}; border: 1px solid {C["border_muted"]}; border-radius: 12px; padding: 18px 20px; font-family: var(--mono); font-size: 13px; }}
  .demo .k {{ color: {C["accent"]}; }} .demo .f {{ color: {C["ai"]}; }}
  .demo .s {{ color: {C["queued"]}; }} .demo .c {{ color: {C["text_dim"]}; }}
  .demo .n {{ color: {C["asap"]}; }} .demo .t {{ color: {C["info"]}; }}
  .demo .u {{ color: {C["user"]}; }} .demo .e {{ color: {C["error"]}; }}
</style>
<h1>{TITLE}</h1>
<p class="lede">A cool blue-violet palette for terminals and agentic coding tools.
Generated from <code>palette.json</code>; regenerate with <code>make preview</code>.</p>

<h2>Core</h2>
<div class="grid">{swatches(C, ORDER[:10])}</div>

<h2>Semantic</h2>
<div class="grid">{swatches(C, ORDER[10:])}</div>

<h2>ANSI</h2>
<div class="strip">{"".join(f'<div title="{k} {A[k]}" style="background:{A[k]}"></div>' for k in ansi_keys)}</div>

<h2>Syntax sample</h2>
<div class="demo">
<span class="c">// {NAME}.js</span><br>
<span class="k">import</span> {{ <span class="u">stream</span> }} <span class="k">from</span> <span class="s">"node:stream"</span>;<br><br>
<span class="k">export async function</span> <span class="f">run</span>(<span class="t">input</span>: <span class="t">string</span>) {{<br>
&nbsp;&nbsp;<span class="k">const</span> <span class="u">count</span> = <span class="n">42</span>;<br>
&nbsp;&nbsp;<span class="k">if</span> (!input) <span class="k">throw new</span> <span class="e">Error</span>(<span class="s">"empty"</span>);<br>
&nbsp;&nbsp;<span class="k">return</span> {{ count }};<br>
}}
</div>
</html>
"""

out = ROOT / "docs" / "preview.html"
out.write_text(html)
print(f"wrote {out}")
