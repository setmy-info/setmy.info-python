#!/usr/bin/env python
"""Verify phase (§2 row 15, "gate"): confirms expected artifacts exist
and are well-formed. Mirrors ``tools/verify.js``, checking Build's
output (dist/build-info.json) rather than Package's (which hasn't run
yet at this point in the sequence)."""

from __future__ import annotations

import json
from pathlib import Path

from workspace_utils import get_workspace_info


def main() -> None:
    workspace = get_workspace_info(Path.cwd())
    build_info_path = workspace.dist_dir / "build-info.json"

    if not build_info_path.exists():
        raise SystemExit(f"Missing build artifact: {build_info_path}")

    try:
        build_info = json.loads(build_info_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(f"Malformed build artifact {build_info_path}: {error}") from error

    for key in ("distName", "importName", "version", "builtAt"):
        if key not in build_info:
            raise SystemExit(f"Build artifact {build_info_path} missing required key: {key}")

    print(f"Verified build artifacts for {workspace.dist_name}")


if __name__ == "__main__":
    main()
