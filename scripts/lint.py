#!/usr/bin/env python
"""Lint phase (§2 row 5, "gate"). Root-level, whole-repo - covers
scripts/ (the orchestration code itself) and every packages/*/src the
same way the JS side's root `npm run lint` explicitly adds `eslint tools`
so the orchestration scripts get lint coverage too, not just the modules
being built."""

import subprocess
import sys

from workspace_utils import ROOT_DIR, venv_bin

if __name__ == "__main__":
    sys.exit(subprocess.run([str(venv_bin("ruff")), "check", "."], cwd=ROOT_DIR).returncode)
