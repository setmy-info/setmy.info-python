#!/usr/bin/env python
"""Security phase (§2 row 14, "report locally, MAY gate in CI"). Root
-level, not fanned per-workspace: pip-audit audits the single shared
.venv environment (plain venv + pip has no per-package dependency
isolation the way `npm audit --workspace=X` gets from npm's nested
node_modules), so running it once at the root is the only meaningful
scope - repeating it per package would just print the identical result
four times. Mirrors ``tools/security.js``'s `npm audit`.

``--skip-editable`` is required, not optional: every packages/* workspace
member is installed editable (bootstrap.py), so without it pip-audit
tries to look up e.g. "setmy-info-demo-module-a" on PyPI, fails ("not
found on PyPI"), and exits non-zero for every single build - a real,
verified failure (caught by actually running this script and checking
the exit code, not assumed), not a hypothetical one. This only skips
OUR OWN editable-installed packages, not their real third-party
dependencies, which still get audited normally.

Deliberately NOT passing ``--strict``: that flag fails the whole audit
on any package pip-audit "couldn't audit" - which includes the four
packages ``--skip-editable`` just told it to skip on purpose, making the
two flags mutually defeating together (also verified by actually running
both combined and watching it fail on the skip itself, not assumed). A
real vulnerability finding already exits non-zero without ``--strict``.

Gate policy (explicit, README "Security gate policy"): this gates on ANY
finding. pip-audit has no severity-threshold flag - unlike Maven
dependency-check's ``failBuildOnCVSS`` or the JS sibling's
``npm audit --audit-level=high`` - so the only knob is per-finding:
``--ignore-vuln <ID>`` for an assessed-and-accepted advisory, added here
with a comment recording why.
"""

import subprocess
import sys

from workspace_utils import ROOT_DIR, ensure_directory, venv_bin

REPORT_PATH = ROOT_DIR / ".artifacts" / "security-report.json"

if __name__ == "__main__":
    print("Running pip-audit for the shared .venv (excluding this repo's own editable installs)")

    ensure_directory(REPORT_PATH.parent)
    pip_audit = str(venv_bin("pip-audit"))

    json_result = subprocess.run(
        [pip_audit, "--skip-editable", "--format=json"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
    )
    REPORT_PATH.write_text(json_result.stdout or "{}", encoding="utf-8")
    print(f"Created {REPORT_PATH}")

    sys.exit(subprocess.run([pip_audit, "--skip-editable"], cwd=ROOT_DIR).returncode)
