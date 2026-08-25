#!/usr/bin/env python
"""Fan a phase out across every packages/* member, in topological order
(dependencies before dependents; reversed for `clean`, same as the JS
side's reverseLifecycles set - a dependent's build output is safe to
remove before its dependency's, but not the other way round if anything
ever needed to inspect a dependency's output while cleaning its own).

Mirrors ``tools/run-workspaces.js``, with one structural difference: npm
workspaces can each individually opt out of a lifecycle script by not
declaring it in package.json, so run-workspaces.js checks for that.
There's no per-package script registry here (root scripts/*.py are
shared, not per-package) - a phase that doesn't apply to a given package
is expected to no-op gracefully itself (e.g. scripts/resources.py exits
early when there's no resources/ directory), same pattern as the JS
side's own no-op phases.

Usage: python scripts/run_workspaces.py <phase> [-- extra args]
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from workspace_utils import (
    ROOT_DIR,
    get_workspaces,
    sort_workspaces_topologically,
    venv_bin,
)

PHASE_SCRIPTS = {
    "clean": "clean.py",
    "validate": "validate.py",
    "resources": "resources.py",
    "build": "build.py",
    "test": "unit_test.py",
    "pre-integration-test": "pre_integration_test.py",
    "integration-test": "integration_test.py",
    "post-integration-test": "post_integration_test.py",
    "pre-e2e-test": "pre_e2e_test.py",
    "e2e-test": "e2e_test.py",
    "post-e2e-test": "post_e2e_test.py",
    "coverage": "coverage.py",
    "verify": "verify.py",
    "package": "package.py",
    "sign": "sign.py",
    "install-local": "install_local.py",
    "publish": "publish.py",
    "deploy": "deploy.py",
    "docs": "docs.py",
    "site": "site.py",
}

REVERSE_LIFECYCLES = {"clean"}

# Phases with a repo-root step that runs once, after the per-module
# fan-out. Maven's `clean` removes everything generated, not just each
# module's own output - see scripts/clean_root.py.
ROOT_FOLLOW_UP_SCRIPTS = {"clean": "clean_root.py"}


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit("Usage: python scripts/run_workspaces.py <phase> [-- extra args]")

    phase = sys.argv[1]
    forward_args = sys.argv[3:] if len(sys.argv) > 2 and sys.argv[2] == "--" else []
    script_name = PHASE_SCRIPTS.get(phase)

    if not script_name:
        sys.exit(f"Unknown phase: {phase}. Known phases: {', '.join(PHASE_SCRIPTS)}")

    script_path = Path(__file__).resolve().parent / script_name
    workspaces = sort_workspaces_topologically(get_workspaces())
    ordered = list(reversed(workspaces)) if phase in REVERSE_LIFECYCLES else workspaces

    python = str(venv_bin("python"))

    if not ordered:
        print(f"No workspace packages found under {ROOT_DIR / 'packages'}.")

    for workspace in ordered:
        print(f"\n=== {workspace.dist_name}: {phase} ===", flush=True)
        subprocess.run(
            [python, str(script_path), *forward_args],
            cwd=workspace.path,
            check=True,
        )

    root_script = ROOT_FOLLOW_UP_SCRIPTS.get(phase)

    if root_script:
        print(f"\n=== repository root: {phase} ===", flush=True)
        subprocess.run(
            [python, str(script_path.parent / root_script), *forward_args],
            cwd=ROOT_DIR,
            check=True,
        )


if __name__ == "__main__":
    main()
