"""Every demo module as a real running instance: ``start_all()`` / ``stop_all()``, called
from the pre/post scripts beside this file (pre_integration_test.py and friends).

Each module starts as ``python -m <module>`` with this same interpreter, in the background:
pid in ``build/servers/<module>.pid``, output in ``build/servers/<module>.log``. ``start_all``
first stops whatever a previous aborted run left behind, then waits until every port answers.
The port is read the way the module itself reads it (``<module>.config()``), so the
``SMI_PROFILES`` / ``SMI_*`` environment the instances start with is the one the tests see.
``stop_all`` is idempoten"""

from __future__ import annotations

import importlib
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT_DIR / "build" / "servers"
MODULES = ["demo_module_a", "demo_module_b", "demo_module_c", "demo_module_d"]
HOST = "127.0.0.1"
PORT_ATTEMPTS = 50
PORT_INTERVAL_SECONDS = 0.2


def module_port(module: str) -> int:
    return int(importlib.import_module(module).config().get("smi.server.port"))


def pid_file(module: str) -> Path:
    return STATE_DIR / f"{module}.pid"


def pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def port_open(port: int) -> bool:
    try:
        with socket.create_connection((HOST, port), timeout=PORT_INTERVAL_SECONDS):
            return True
    except OSError:
        return False


def stop(module: str) -> None:
    file = pid_file(module)
    if not file.exists():
        print(f"{module}: not running (no {file.relative_to(ROOT_DIR)})")
        return
    pid = int(file.read_text(encoding="utf-8").strip() or 0)
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError, PermissionError:
        print(f"{module}: pid {pid} already gone")
    else:
        for _ in range(PORT_ATTEMPTS):
            if not pid_alive(pid):
                break
            time.sleep(PORT_INTERVAL_SECONDS)
        print(f"{module}: stopped pid {pid}")
    file.unlink(missing_ok=True)


def start(module: str) -> None:
    port = module_port(module)
    if port_open(port):
        sys.exit(f"{module}: port {port} is already in use - a stray instance from elsewhere?")
    log = (STATE_DIR / f"{module}.log").open("ab")
    process = subprocess.Popen(
        [sys.executable, "-m", module],
        cwd=ROOT_DIR,
        stdin=subprocess.DEVNULL,
        stdout=log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    pid_file(module).write_text(str(process.pid), encoding="utf-8")
    for _ in range(PORT_ATTEMPTS):
        if process.poll() is not None:
            sys.exit(f"{module}: exited with {process.returncode} before opening port {port}")
        if port_open(port):
            print(f"{module}: pid {process.pid} listening on http://{HOST}:{port}/")
            return
        time.sleep(PORT_INTERVAL_SECONDS)
    sys.exit(f"{module}: did not open port {port}")


def stop_all() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    for module in MODULES:
        stop(module)


def start_all() -> None:
    stop_all()
    for module in MODULES:
        start(module)
