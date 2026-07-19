#!/usr/bin/env python
"""Format phase, auto-fix mode. Root-level, whole-repo, single command -
same shape as the JS side's root `npm run format` (`prettier --write .`).
Not fanned out per-workspace: ruff, like prettier, already handles a
whole tree in one pass via [tool.ruff] in the root pyproject.toml."""

import subprocess
import sys

from workspace_utils import ROOT_DIR, venv_bin

if __name__ == "__main__":
    sys.exit(subprocess.run([str(venv_bin("ruff")), "format", "."], cwd=ROOT_DIR).returncode)
