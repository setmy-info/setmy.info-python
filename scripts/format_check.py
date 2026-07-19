#!/usr/bin/env python
"""Format-check phase (§2 row 4, "gate"): MUST NOT modify files (§10.3 -
this exact "the checker silently auto-fixes" mistake happened once on
the JS side with `prettier --write . --check`). `ruff format --check`
and plain `ruff format` are documented as genuinely separate code paths
(unlike prettier's flag-precedence gotcha) - confirmed against a
deliberately misformatted file as part of this repo's end-to-end
verification pass, see report.md."""

import subprocess
import sys

from workspace_utils import ROOT_DIR, venv_bin

if __name__ == "__main__":
    sys.exit(
        subprocess.run([str(venv_bin("ruff")), "format", "--check", "."], cwd=ROOT_DIR).returncode
    )
