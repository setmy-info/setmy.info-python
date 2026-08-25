#!/usr/bin/env python
"""Bootstrap phase (§2 row 1, "gate"): reproducible dependency install.

Maven `mvn dependency:go-offline` / npm `npm ci` equivalent. Since this
repo uses plain venv + pip (project decision, not uv/poetry - no native
Python workspace manifest), "reproducible" here means: create ``.venv``
if it doesn't exist yet (an existing one is reused, not recreated -
``rm -rf .venv`` first for a truly from-scratch install), then a single
``pip install -r requirements.txt`` against pinned versions - org standard
for this repo family (every sibling repo, e.g. python-runner, keeps one
requirements.txt the same way). That file lists this repo's own
``packages/*`` members as ``-e`` entries alongside the pinned dev
tooling; pip resolves the whole set together in one pass, so listing
order doesn't need to be topological (verified against a deliberately
reverse-ordered list) the way the phase fan-out in run_workspaces.py
still does.

Run with the SYSTEM python (whatever creates ``.venv``), not with
``.venv``'s own python - that's the one phase where that distinction
matters, because ``.venv`` doesn't exist yet the first time this runs.
Every install after venv creation goes through ``.venv/bin/pip``
explicitly, never a bare/system ``pip``.
"""

from __future__ import annotations

import subprocess
import sys

from workspace_utils import ROOT_DIR, VENV_DIR, venv_bin


def run(args: list[str]) -> None:
    print(f"+ {' '.join(args)}")
    subprocess.run(args, cwd=ROOT_DIR, check=True)


def main() -> None:
    if not VENV_DIR.exists():
        print(f"Creating venv at {VENV_DIR}")
        run([sys.executable, "-m", "venv", str(VENV_DIR)])
    else:
        print(f"Reusing existing venv at {VENV_DIR}")

    pip = str(venv_bin("pip"))

    run([pip, "install", "--upgrade", "pip"])
    run([pip, "install", "-r", "requirements.txt"])


if __name__ == "__main__":
    main()
