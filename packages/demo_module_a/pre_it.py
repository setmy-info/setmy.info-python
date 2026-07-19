"""Loaded by scripts/workspace_hook.py during pre-integration-test (and,
via pre_e2e.py, pre-e2e-test too). Starts the shared http_server.py
against this module's own web/ dir and port, matching [tool.server] in
this module's pyproject.toml."""

import subprocess
import sys


def run(workspace):
    http_server = workspace.path.parent.parent / "scripts" / "http_server.py"
    subprocess.run(
        [sys.executable, str(http_server), "start", "--port", "48001", "--directory", "web"],
        cwd=workspace.path,
        check=True,
    )
