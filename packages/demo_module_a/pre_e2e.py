"""Same server start as pre_it.py - e2e reuses the integration-test
server rather than standing up a second one."""

import subprocess
import sys


def run(workspace):
    http_server = workspace.path.parent.parent / "scripts" / "http_server.py"
    subprocess.run(
        [sys.executable, str(http_server), "start", "--port", "48001", "--directory", "web"],
        cwd=workspace.path,
        check=True,
    )
