#!/usr/bin/env python
"""Publish phase (§2 row 20, "gate, dry-run by default" - §10.1, §3.4).

Pure decision logic (resolve_branch/resolve_publish_version) is kept
importable and unit-tested (scripts/test/unit/test_publish.py) exactly
like the JS side's tools/publish.js exports resolveDistTag/resolveBranch
for the same reason - no subprocess, no fs, no network in those two
functions.

PyPI has no npm-style dist-tags; the standard equivalent (§3.4 allows a
different channel scheme as long as the three-way distinction holds) is
a PEP 440 version suffix: `master` publishes the plain declared version,
`release*` gets an `rcN` suffix, `devel*` gets a `.devN` suffix, where N
is a UTC timestamp - good enough to keep every dry-run/real publish
version-string unique without a real build-number source wired in yet
(same "not a design question, blocked on real infrastructure" territory
as requirements-rules.md §15's other real-publish/deploy open items).

twine has no native --dry-run flag (§10.2 - verify the ecosystem's own
quirk rather than assume npm's flag translates 1:1): `twine check`
validates the built distribution without uploading anything, which is
the actual dry-run-equivalent default here; only `PUBLISH_EXECUTE=true`
calls `twine upload` for real.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from workspace_utils import ROOT_DIR, find_dist_files, get_workspace_info, venv_bin


def resolve_branch(workspace_path: Path) -> str:
    if os.environ.get("BRANCH_NAME"):
        return os.environ["BRANCH_NAME"]

    if os.environ.get("CI_BRANCH_NAME"):
        return os.environ["CI_BRANCH_NAME"]

    try:
        result = subprocess.run(
            [shutil.which("git") or "git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=workspace_path,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def resolve_publish_version(branch_name: str, base_version: str) -> str | None:
    if branch_name == "master":
        return base_version

    if branch_name.startswith("release"):
        return f"{base_version}rc{int(time.time())}"

    if branch_name.startswith("devel"):
        return f"{base_version}.dev{int(time.time())}"

    # hotfix*: a candidate for master - PEP 440 has no npm-style dist-tags, so
    # it takes the same rcN pre-release suffix a release branch does.
    if branch_name.startswith("hotfix"):
        return f"{base_version}rc{int(time.time())}"

    return None


def main() -> None:
    workspace = get_workspace_info(Path.cwd())
    branch = resolve_branch(workspace.path)
    version = resolve_publish_version(branch, workspace.version)

    if version is None:
        print(
            f'Skipping publish for {workspace.dist_name}: branch "{branch}" is not a '
            "publish branch (master/devel*/release*)."
        )
        return

    # Only the wheel + sdist of the module's *current* declared version -
    # not everything in the artifacts dir (install_local.py leaves an
    # install-check-venv/ directory alongside, and `twine check` errors out
    # on a non-distribution path - verified, this failed for real before the
    # glob was narrowed), and not a stale older-version file either.
    artifacts_dir = ROOT_DIR / ".artifacts" / workspace.dist_name
    dists = find_dist_files(artifacts_dir, workspace.dist_name, workspace.version)

    if not dists:
        sys.exit(
            f"No packaged artifacts for {workspace.dist_name}@{workspace.version} under "
            f"{artifacts_dir} (run package first)"
        )

    execute = os.environ.get("PUBLISH_EXECUTE") == "true"
    twine = str(venv_bin("twine"))

    if execute:
        print(f"Publishing {workspace.dist_name}@{version} (branch {branch})")
        subprocess.run([twine, "upload", *[str(d) for d in dists]], check=True)
    else:
        print(f"Dry-run publishing {workspace.dist_name}@{version} (branch {branch})")
        subprocess.run([twine, "check", *[str(d) for d in dists]], check=True)


if __name__ == "__main__":
    main()
