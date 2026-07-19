import subprocess
import sys


def run(workspace):
    http_server = workspace.path.parent.parent / "scripts" / "http_server.py"
    subprocess.run(
        [sys.executable, str(http_server), "stop", "--port", "48021"],
        cwd=workspace.path,
        check=True,
    )
