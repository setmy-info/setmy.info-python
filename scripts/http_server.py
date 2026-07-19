#!/usr/bin/env python
"""Start/stop a background static file server for e2e "running instance"
tests, or run one in the foreground.

Mirrors ``setmy.info-js``'s ``tools/http-server.js``: same
start/stop/serve subcommands, same per-port state file recording the
child's pid so a later ``stop`` can find and kill it, same
"config.server" convention read from the workspace's own manifest
(``pyproject.toml``'s ``[tool.server]`` table here, in place of npm's
``package.json`` ``config.server``). Delegates actual file-serving to
Python's own ``http.server.SimpleHTTPRequestHandler`` (already
traversal-safe and content-type-aware) rather than re-implementing it.

Usage:
    python scripts/http_server.py [start|stop] [--port <port>] [--directory <dir>]
    python scripts/http_server.py serve --port <port> --directory <dir>
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import tomllib
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from workspace_utils import ROOT_DIR, ensure_directory

STATE_DIR = ROOT_DIR / ".artifacts" / "http-servers"


def _workspace_server_config() -> dict | None:
    pyproject_path = Path.cwd() / "pyproject.toml"

    if not pyproject_path.exists():
        return None

    with pyproject_path.open("rb") as handle:
        pyproject = tomllib.load(handle)

    return pyproject.get("tool", {}).get("server")


def _resolve_port(raw_port: str | None, server_config: dict | None) -> int:
    port = raw_port or (server_config or {}).get("port")

    if not port:
        sys.exit("Missing required option: --port")

    port = int(port)

    if not (1 <= port <= 65535):
        sys.exit(f"Invalid port: {port}")

    return port


def _resolve_directory(raw_directory: str | None, server_config: dict | None) -> Path:
    directory = raw_directory or (server_config or {}).get("directory")

    if not directory:
        sys.exit("Missing required option: --directory")

    resolved = (Path.cwd() / directory).resolve()

    if not resolved.is_dir():
        sys.exit(f"Directory does not exist: {resolved}")

    return resolved


def _state_file(port: int) -> Path:
    ensure_directory(STATE_DIR)
    return STATE_DIR / f"{port}.json"


def start_server(args: argparse.Namespace) -> None:
    server_config = _workspace_server_config()
    port = _resolve_port(args.port, server_config)
    directory = _resolve_directory(args.directory, server_config)
    state_file = _state_file(port)

    if state_file.exists():
        sys.exit(f"HTTP server for port {port} is already registered.")

    process = subprocess.Popen(
        [
            sys.executable,
            str(Path(__file__).resolve()),
            "serve",
            "--port",
            str(port),
            "--directory",
            str(directory),
        ],
        cwd=ROOT_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL,
        start_new_session=True,
    )

    state_file.write_text(
        json.dumps({"pid": process.pid, "port": port, "directory": str(directory)}, indent=2),
        encoding="utf-8",
    )

    print(f"Started HTTP server on port {port} serving {directory}")


def stop_server(args: argparse.Namespace) -> None:
    server_config = _workspace_server_config()
    port = _resolve_port(args.port, server_config)
    state_file = _state_file(port)

    if not state_file.exists():
        print(f"No HTTP server registered for port {port}")
        return

    state = json.loads(state_file.read_text(encoding="utf-8"))

    try:
        os.kill(state["pid"], signal.SIGTERM)
    except ProcessLookupError:
        pass

    state_file.unlink(missing_ok=True)
    print(f"Stopped HTTP server on port {port}")


def serve(args: argparse.Namespace) -> None:
    server_config = _workspace_server_config()
    port = _resolve_port(args.port, server_config)
    directory = _resolve_directory(args.directory, server_config)

    handler = partial(SimpleHTTPRequestHandler, directory=str(directory))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    server.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", nargs="?", default="start", choices=["start", "stop", "serve"])
    parser.add_argument("--port")
    parser.add_argument("--directory")
    args = parser.parse_args()

    {"start": start_server, "stop": stop_server, "serve": serve}[args.command](args)


if __name__ == "__main__":
    main()
