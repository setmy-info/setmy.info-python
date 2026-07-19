#!/usr/bin/env python
"""API docs, part of the Site phase (§8.1's "API documentation generated
from source-level doc comments"). Uses ``pdoc`` (the third-party
package, not stdlib ``pydoc``) - stable, actively maintained, widely
used (16 major versions), and the same tool ADR-0045's Python column
already anticipated for this row. Runs against the installed,
importable package - not the raw source tree - so it reflects what a
consumer actually sees, same reasoning as running integration/e2e tests
against the built artifact rather than source (§7.3)."""

from __future__ import annotations

from pathlib import Path

import pdoc
from workspace_utils import get_workspace_info


def main() -> None:
    workspace = get_workspace_info(Path.cwd())
    out_dir = workspace.path / "site" / "docs"
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Generating API docs for {workspace.dist_name}")

    pdoc.pdoc(workspace.import_name, output_directory=out_dir)

    generated = out_dir / f"{workspace.import_name}.html"
    if generated.exists():
        generated.replace(out_dir / "index.html")

    print(f"Created {out_dir / 'index.html'}")


if __name__ == "__main__":
    main()
