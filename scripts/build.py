#!/usr/bin/env python
"""Build/Compile phase (§2 row 7, "gate"). A documented divergence from
the JS side, not a silently-dropped phase (§1.3): plain Python has no
transpile/bundle/minify step - source *is* the distributable artifact
(Package, §2 row 16, is what actually produces something new: sdist +
wheel). What Build legitimately still gates here is import-time
correctness - a real signal Maven's `compile` phase also gives you
(does it compile at all) that unit test collection alone would catch
later and less clearly. Runs the import in a subprocess against the
venv's python, not an in-process `importlib.import_module`, so a
SyntaxError in the module under test can't crash this script's own
process before it gets a chance to report which module failed.

Writes ``dist/build-info.json`` as this phase's actual output artifact -
verify.py (§2 row 15, which runs *before* Package) needs something
concrete produced by Build to confirm exists, the same relationship
JS's verify.js has to build.js's dist/index.js.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

from workspace_utils import ROOT_DIR, ensure_directory, get_workspace_info, venv_bin


def main() -> None:
    workspace = get_workspace_info(Path.cwd())

    print(f"Build (import smoke-check) for {workspace.dist_name}")

    python = str(venv_bin("python"))
    result = subprocess.run([python, "-c", f"import {workspace.import_name}"], cwd=ROOT_DIR)

    if result.returncode != 0:
        sys.exit(f"Import failed for {workspace.import_name} - see error above")

    print(f"OK: {workspace.import_name} imports cleanly")

    ensure_directory(workspace.dist_dir)
    build_info = {
        "distName": workspace.dist_name,
        "importName": workspace.import_name,
        "version": workspace.version,
        "builtAt": datetime.now(UTC).isoformat(),
    }
    (workspace.dist_dir / "build-info.json").write_text(
        json.dumps(build_info, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Created {workspace.dist_dir / 'build-info.json'}")


if __name__ == "__main__":
    main()
