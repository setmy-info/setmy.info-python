#!/usr/bin/env python
"""Shared test-phase runner. Mirrors ``tools/run-tests.js``'s
``runPhaseTests``: given a tier name (unit/integration/e2e), run pytest
against the current workspace's ``test/<tier>`` directory if it exists,
no-op (not an error) if it doesn't - same as every other phase's "not
applicable to this module" handling.

Not runnable directly - imported by unit_test.py/integration_test.py/e2e_test.py.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from workspace_utils import get_workspace_info, venv_bin

PHASE_DIRS = {"unit": "unit", "integration": "integration", "e2e": "e2e"}


def run_phase_tests(phase: str, extra_args: list[str] | None = None) -> None:
    workspace = get_workspace_info(Path.cwd())
    relative_dir = PHASE_DIRS.get(phase)

    if relative_dir is None:
        sys.exit(f"Unknown test phase: {phase}")

    phase_dir = workspace.path / "test" / relative_dir

    if not phase_dir.exists() or not any(phase_dir.glob("test_*.py")):
        print(f"No {phase} tests found for {workspace.dist_name}")
        return

    print(f"Running {phase} tests for {workspace.dist_name}", flush=True)

    pytest = str(venv_bin("pytest"))
    result = subprocess.run([pytest, str(phase_dir), *(extra_args or [])], cwd=workspace.path)

    if result.returncode != 0:
        sys.exit(result.returncode)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_phase_tests(sys.argv[1], sys.argv[2:])
