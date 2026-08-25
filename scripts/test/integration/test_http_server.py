"""Integration test for http_server.py - spawns it as a real subprocess,
makes a real HTTP request against a real listening server, and tears it
down again. Not a unit test: real subprocess, real socket, real
response (§7.7)."""

from __future__ import annotations

import json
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


def test_start_replaces_stale_registration(tmp_path):
    """A state file whose pid is dead (a Ctrl-C between pre- and
    post-integration-test) must be treated as stale and replaced, not
    fail with "already registered" (report.md Round 3)."""
    (tmp_path / "index.html").write_text("<h1>stale</h1>", encoding="utf-8")
    port = "45932"
    root = SCRIPTS_DIR.parent
    state_file = root / ".artifacts" / "http-servers" / f"{port}.json"

    # A pid that is guaranteed dead: a process we spawned and already reaped.
    dead_pid = subprocess.Popen([sys.executable, "-c", "pass"])
    dead_pid.wait()

    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(
        json.dumps({"pid": dead_pid.pid, "port": int(port), "directory": str(tmp_path)}),
        encoding="utf-8",
    )

    start = subprocess.run(
        [sys.executable, str(HTTP_SERVER), "start", "--port", port, "--directory", str(tmp_path)],
        capture_output=True,
        text=True,
        cwd=root,
    )

    try:
        assert start.returncode == 0, start.stderr
        assert "stale" in start.stdout
        assert json.loads(state_file.read_text(encoding="utf-8"))["pid"] != dead_pid.pid
    finally:
        subprocess.run([sys.executable, str(HTTP_SERVER), "stop", "--port", port], cwd=root)


def test_start_still_fails_on_live_registration(tmp_path):
    (tmp_path / "index.html").write_text("<h1>live</h1>", encoding="utf-8")
    port = "45933"
    root = SCRIPTS_DIR.parent
    cmd = [sys.executable, str(HTTP_SERVER), "start", "--port", port, "--directory", str(tmp_path)]

    first = subprocess.run(cmd, capture_output=True, text=True, cwd=root)
    assert first.returncode == 0, first.stderr

    try:
        second = subprocess.run(cmd, capture_output=True, text=True, cwd=root)
        assert second.returncode != 0
        assert "already registered" in second.stderr
    finally:
        subprocess.run([sys.executable, str(HTTP_SERVER), "stop", "--port", port], cwd=root)
