"""Loaded by scripts/workspace_hook.py during post-integration-test (and,
via post_e2e.py, post-e2e-test too). Stops the server pre_it.py started -
runs even if the tests themselves failed (§7.4)."""

import subprocess
import sys


def run(workspace):
    http_server = workspace.path.parent.parent / "scripts" / "http_server.py"
    subprocess.run(
        [sys.executable, str(http_server), "stop", "--port", "48001"],
        cwd=workspace.path,
        check=True,
    )
