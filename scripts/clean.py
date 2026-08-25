#!/usr/bin/env python
"""Clean phase (§2 row 2, "gate"): remove all generated output. Safe to
run from a dirty state. Mirrors ``tools/clean.js``'s target list,
adapted to what Python's own tools actually generate.

This is the per-module half only. The repo-root generated output
(``.artifacts/`` incl. registered test HTTP servers, ``.deploy/``,
``.signatures/``, root ``site/``) is removed by ``scripts/clean_root.py``,
which ``run_workspaces.py clean`` runs after this fan-out."""

from __future__ import annotations

from pathlib import Path

from workspace_utils import get_workspace_info, remove_directory

TARGET_DIRS = [
    "dist",
    "build",
    "coverage",
    "htmlcov",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".cache",
    ".tmp",
    "site",
]


def main() -> None:
    workspace = get_workspace_info(Path.cwd())

    print(f"Cleaning workspace: {workspace.dist_name}")
    print(f"Location: {workspace.path}")

    for target in TARGET_DIRS:
        directory = workspace.path / target
        remove_directory(directory)
        print(f"Removed {directory}")

    for pycache in workspace.path.rglob("__pycache__"):
        remove_directory(pycache)

    for egg_info in workspace.path.glob("src/*.egg-info"):
        remove_directory(egg_info)

    print("Clean completed")


if __name__ == "__main__":
    main()
