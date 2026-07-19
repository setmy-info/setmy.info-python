"""Integration test for http_server.py - spawns it as a real subprocess,
makes a real HTTP request against a real listening server, and tears it
down again. Not a unit test: real subprocess, real socket, real
response (§7.7)."""

from __future__ import annotations

import subprocess
import sys
import time
import urllib.request
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent.parent
HTTP_SERVER = SCRIPTS_DIR / "http_server.py"


def test_start_serve_stop(tmp_path):
    (tmp_path / "index.html").write_text("<h1>hello</h1>", encoding="utf-8")
    port = "45931"

    start = subprocess.run(
        [sys.executable, str(HTTP_SERVER), "start", "--port", port, "--directory", str(tmp_path)],
        capture_output=True,
        text=True,
        cwd=SCRIPTS_DIR.parent,
    )
    assert start.returncode == 0, start.stderr

    try:
        body = None
        for _ in range(20):
            try:
                url = f"http://127.0.0.1:{port}/index.html"
                with urllib.request.urlopen(url, timeout=1) as response:
                    body = response.read().decode("utf-8")
                break
            except OSError:
                time.sleep(0.1)

        assert body == "<h1>hello</h1>"
    finally:
        subprocess.run(
            [sys.executable, str(HTTP_SERVER), "stop", "--port", port],
            cwd=SCRIPTS_DIR.parent,
            check=True,
        )
