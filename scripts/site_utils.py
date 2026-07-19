"""Shared HTML page rendering for site.py/aggregate_site.py. Mirrors
``tools/site-utils.js`` (same escaping, same minimal inline-styled page
shell)."""

from __future__ import annotations

import html
from pathlib import Path


def escape_html(value: object) -> str:
    return html.escape(str(value), quote=True)


def render_page(title: str, body_html: str) -> str:
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{escape_html(title)}</title>
    <style>
      body {{ font-family: system-ui, sans-serif; margin: 2rem; color: #1a1a1a; }}
      table {{ border-collapse: collapse; width: 100%; margin-top: 1rem; }}
      th, td {{ border: 1px solid #ccc; padding: 0.4rem 0.6rem; text-align: left;
        font-size: 0.9rem; }}
      th {{ background: #f0f0f0; }}
      nav a {{ margin-right: 1rem; }}
      .ok {{ color: #1a7a1a; }}
      .warn {{ color: #a06a00; }}
      .error {{ color: #b30000; }}
    </style>
  </head>
  <body>
    <h1>{escape_html(title)}</h1>
    {body_html}
  </body>
</html>
"""


def write_page(file_path: Path, title: str, body_html: str) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(render_page(title, body_html), encoding="utf-8")
