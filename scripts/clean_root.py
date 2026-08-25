#!/usr/bin/env python
"""Root-level half of the Clean phase (§2 row 2, "MUST be safe to run from
a dirty state"). Run automatically by ``run_workspaces.py clean`` after
the per-module fan-out - the one command developers and CI already run
for Clean (README "Lifecycle", the Jenkinsfile Preparation stage,
``Jenkinsfile`` Preparation stage) does all of it, no second command to
remember. Runnable on its own too.

Maven's ``clean`` removes ``target/`` - *everything* generated - and a
fresh ``mvn clean verify`` always works from a dirty state. Per-module
``clean.py`` only ever covered the module's own ``dist/``/caches; nothing
removed the repo-root output directories, and nothing stopped a test HTTP
server left behind by a Ctrl-C between ``pre-integration-test`` and
``post-integration-test`` (the ``post { always }`` guarantee only holds
inside the CI wrappers). A leftover registration in
``.artifacts/http-servers/<port>.json`` then wedged the next
``pre-integration-test`` with "already registered" until someone deleted
it by hand. Ported from ``setmy.info-js/report.md`` Round 10, item 46.

Order matters: servers are stopped *before* ``.artifacts/`` is removed,
because the registrations live inside it.
"""

from __future__ import annotations

import json
import os
import signal
from pathlib import Path

from workspace_utils import ROOT_DIR, remove_directory

HTTP_SERVER_STATE_DIR = ROOT_DIR / ".artifacts" / "http-servers"

ROOT_TARGET_DIRS = [
    ".artifacts",
    ".deploy",
    ".signatures",
    "site",
]


def stop_registered_servers(state_dir: Path = HTTP_SERVER_STATE_DIR) -> int:
    """SIGTERM every pid registered under ``state_dir``; a pid that is
    already dead (or not ours to signal) is ignored. Returns how many
    registrations were found."""
    if not state_dir.is_dir():
        return 0

    state_files = sorted(state_dir.glob("*.json"))

    for state_file in state_files:
        try:
            pid = int(json.loads(state_file.read_text(encoding="utf-8"))["pid"])
        except (ValueError, KeyError, TypeError, OSError):
            print(f"Ignoring unreadable server registration {state_file}")
            state_file.unlink(missing_ok=True)
            continue

        try:
            os.kill(pid, signal.SIGTERM)
            print(f"Stopped HTTP server pid {pid} ({state_file.name})")
        except ProcessLookupError:
            print(f"HTTP server pid {pid} ({state_file.name}) already gone")
        except PermissionError:
            print(f"HTTP server pid {pid} ({state_file.name}) is not ours to stop; ignoring")

        state_file.unlink(missing_ok=True)

    return len(state_files)


def main() -> None:
    print(f"Cleaning repository root: {ROOT_DIR}")

    stopped = stop_registered_servers()
    print(f"HTTP server registrations handled: {stopped}")

    for target in ROOT_TARGET_DIRS:
        directory = ROOT_DIR / target
        remove_directory(directory)
        print(f"Removed {directory}")

    print("Root clean completed")


if __name__ == "__main__":
    main()
