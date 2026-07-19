#!/usr/bin/env python
"""Root-level aggregated site (§8.3): one page linking every module's
own site, the reactor-level `mvn site` page equivalent. Mirrors
``tools/aggregate-site.js``."""

from __future__ import annotations

from site_utils import write_page
from workspace_utils import ROOT_DIR, get_workspaces


def main() -> None:
    site_dir = ROOT_DIR / "site"
    workspaces = get_workspaces()

    links = []
    for workspace in workspaces:
        index = workspace.path / "site" / "index.html"
        if index.exists():
            relative = index.relative_to(site_dir, walk_up=True)
            links.append(f'<li><a href="{relative}">{workspace.dist_name}</a></li>')

    write_page(
        site_dir / "index.html",
        "setmy.info-python - project site",
        f"<p>Modules:</p><ul>{''.join(links)}</ul>",
    )

    print(f"Created {site_dir / 'index.html'}")


if __name__ == "__main__":
    main()
