"""Same server stop as post_it.py."""

import subprocess
import sys


def run(workspace):
    http_server = workspace.path.parent.parent / "scripts" / "http_server.py"
    subprocess.run(
        [sys.executable, str(http_server), "stop", "--port", "48001"],
        cwd=workspace.path,
        check=True,
    )
