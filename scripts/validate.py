#!/usr/bin/env python
"""Validate phase (§2 row 3, "gate"): structural sanity + type-check for
a module that opted into the typed mode (§9.2). Mirrors ``tools/validate.js``:
same required-field checks translated to pyproject.toml's shape, and the
same "only type-check if the module opted in" rule - a module opts in
purely by having its own ``[tool.mypy]`` table (Workspace.is_typed),
exactly mirroring the JS side's tsconfig.json-presence check. Nothing
here performs the type-check itself if it's Build's job instead (§2 row
7 note) - mypy here IS the type-check, there's no separate compile step
that could duplicate it, since Python has no ahead-of-time compile phase.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from workspace_utils import get_workspace_info, venv_bin


def main() -> None:
    workspace = get_workspace_info(Path.cwd())

    print(f"Validating workspace: {workspace.dist_name}")
    print(f"Location: {workspace.path}")

    errors: list[str] = []
    project = workspace.pyproject.get("project", {})

    if not project.get("name"):
        errors.append("pyproject.toml: [project].name missing")

    if not project.get("version"):
        errors.append("pyproject.toml: [project].version missing")

    init_path = workspace.src_dir / "__init__.py"
    if not init_path.exists():
        errors.append(f"source entry missing: {init_path.relative_to(workspace.path)}")

    build_backend = workspace.pyproject.get("build-system", {}).get("build-backend")
    if build_backend != "hatchling.build":
        errors.append("pyproject.toml: [build-system].build-backend must be hatchling.build")

    if workspace.is_typed:
        mypy = str(venv_bin("mypy"))
        result = subprocess.run(
            [mypy, "--strict", str(workspace.src_dir)],
            cwd=workspace.path,
        )
        if result.returncode != 0:
            errors.append("mypy type-check failed (see mypy output above)")

    if errors:
        print("\nValidation failed:")
        for error in errors:
            print(f"- {error}")
        sys.exit(1)

    print("Validation successful")


if __name__ == "__main__":
    main()
