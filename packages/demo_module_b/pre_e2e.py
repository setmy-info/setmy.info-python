import subprocess
import sys


def run(workspace):
    http_server = workspace.path.parent.parent / "scripts" / "http_server.py"
    subprocess.run(
        [sys.executable, str(http_server), "start", "--port", "48011", "--directory", "web"],
        cwd=workspace.path,
        check=True,
    )
