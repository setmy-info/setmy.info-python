#!/usr/bin/env python
"""Runs the build tooling's own test suite (§7.7) - scripts/*.py, not
the modules being built. Classified the same way §7.7 requires: a test
that imports and calls a function directly, in-process, is a unit test
regardless of it "testing a build tool"; a test that spawns a real
subprocess and observes external side effects (a real server listening,
a real HTTP response) is an integration test, full stop. Kept as its
own explicit lifecycle step (called from the Jenkinsfile/ci-local
directly, once, before the per-package fan-out) rather than silently
prefixed into unit_test.py/integration_test.py the way the JS side
prefixes `tools/test/unit/*.test.js` into its root `npm test` - Python
has no per-directory script-name-scoping trick to lean on for that, and
forcing one in would be worse than just being explicit.
"""

from __future__ import annotations

import subprocess
import sys

from workspace_utils import ROOT_DIR, venv_bin

TEST_DIRS = ["scripts/test/unit", "scripts/test/integration"]


def main() -> None:
    pytest = str(venv_bin("pytest"))
    existing = [d for d in TEST_DIRS if (ROOT_DIR / d).exists()]

    if not existing:
        print("No tooling tests found under scripts/test/")
        return

    result = subprocess.run([pytest, *existing], cwd=ROOT_DIR)
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
