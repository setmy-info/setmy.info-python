#!/usr/bin/env python
"""Coverage phase (§2 row 13, "report" - non-gating). Runs the
workspace's unit tests under coverage.py, prints a text summary. Mirrors
``tools/coverage.js`` (which runs the unit-test phase with
``--experimental-test-coverage``): same "coverage IS the unit tests,
instrumented" relationship, not a separate test run.

The per-module ``.coverage`` data file this leaves behind is also what
``site.py`` renders into an HTML report - re-run here rather than
re-running tests a second time from site.py.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from workspace_utils import get_workspace_info, venv_bin


def main() -> None:
    workspace = get_workspace_info(Path.cwd())
    unit_dir = workspace.path / "test" / "unit"

    if not unit_dir.exists() or not any(unit_dir.glob("test_*.py")):
        print(f"No unit tests to measure coverage for {workspace.dist_name}")
        return

    coverage_bin = str(venv_bin("coverage"))
    data_file = workspace.path / ".coverage"

    print(f"Running coverage for {workspace.dist_name}")
    result = subprocess.run(
        [
            coverage_bin,
            "run",
            f"--data-file={data_file}",
            f"--source={workspace.import_name}",
            "-m",
            "pytest",
            str(unit_dir),
        ],
        cwd=workspace.path,
    )

    if result.returncode != 0:
        sys.exit(result.returncode)

    subprocess.run(
        [coverage_bin, "report", f"--data-file={data_file}"],
        cwd=workspace.path,
        check=True,
    )


if __name__ == "__main__":
    main()
