#!/usr/bin/env python
"""Install-local phase (§2 row 19, "gate"): installs the built artifact
into the local toolchain's cache/store for other local projects to
consume - Maven's `mvn install` into ~/.m2.

This repo's own workspace packages are already editable-installed into
the shared .venv by bootstrap.py, so re-installing the same source in
the same way here would be exactly the no-op the JS side's own
report.md already flags as "questionable relevance" for its own
install-local (backlog item 11 there: "repurpose into a genuinely
useful packed-tarball consumer test... catches broken files/exports
before publish"). This is that repurposing, done directly: install the
*packaged* wheel (Package phase's actual output, not the editable dev
install) into a disposable, throwaway venv and confirm it imports
cleanly standalone - catching a packaging bug (missing package data, a
wrong `packages` list) that an editable install can silently mask,
since editable installs point straight at the source tree and never
exercise the wheel's own file inclusion rules.

The throwaway venv is genuinely empty, unlike the shared dev .venv - a
module with local workspace dependencies (e.g. demo_module_c needs a
and b) would fail here with "no matching distribution found" the moment
pip tries to resolve those from PyPI, since none of these demo packages
are actually published. Verified by hitting this for real on module c
before adding the fix below, not assumed. Fix: also install every local
dependency's own already-packaged wheel (transitively, via the same
Workspace.local_dependencies graph bootstrap.py's topo-sort walks) into
the same throwaway venv, in one `pip install` call alongside this
module's own wheel - pip resolves each from the other local files given
directly, no index lookup needed for any of them.

Every wheel - this module's and each local dependency's - is selected by
the *current* version declared in that module's own pyproject.toml, not
by "newest-looking filename": ``sorted(glob)[-1]`` is lexicographic and
picks ``1.9.0`` over ``1.10.0``. Missing a wheel for the current version
is a hard failure with a clear message, not a silent fallback.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from workspace_utils import ROOT_DIR, find_dist_files, get_workspaces, remove_directory


def transitive_local_wheels(
    dist_name: str, workspaces_by_name: dict, artifacts_dir: Path
) -> list[Path]:
    seen: set[str] = set()
    ordered_wheels: list[Path] = []

    def visit(name: str) -> None:
        if name in seen:
            return
        seen.add(name)

        workspace = workspaces_by_name[name]
        for dependency in workspace.local_dependencies:
            visit(dependency)

        wheels = [
            d
            for d in find_dist_files(artifacts_dir / name, name, workspace.version)
            if d.suffix == ".whl"
        ]
        if not wheels:
            sys.exit(
                f"No packaged wheel for {name}@{workspace.version} under "
                f"{artifacts_dir / name} (run package first)"
            )
        ordered_wheels.append(wheels[0])

    visit(dist_name)
    return ordered_wheels


def main() -> None:
    workspaces_by_name = {w.dist_name: w for w in get_workspaces()}
    workspace = workspaces_by_name[
        next(name for name, w in workspaces_by_name.items() if w.path == Path.cwd())
    ]

    artifacts_root = ROOT_DIR / ".artifacts"
    own_artifacts_dir = artifacts_root / workspace.dist_name
    own_wheels = [
        d
        for d in find_dist_files(own_artifacts_dir, workspace.dist_name, workspace.version)
        if d.suffix == ".whl"
    ]

    if not own_wheels:
        sys.exit(
            f"No packaged wheel for {workspace.dist_name}@{workspace.version} under "
            f"{own_artifacts_dir} (run package first)"
        )

    wheels_to_install = transitive_local_wheels(
        workspace.dist_name, workspaces_by_name, artifacts_root
    )

    check_venv = own_artifacts_dir / "install-check-venv"

    remove_directory(check_venv)
    subprocess.run([sys.executable, "-m", "venv", str(check_venv)], check=True)

    def bin_in(venv_dir: Path, name: str) -> str:
        subdir, suffix = ("Scripts", ".exe") if sys.platform == "win32" else ("bin", "")
        return str(venv_dir / subdir / f"{name}{suffix}")

    pip = bin_in(check_venv, "pip")
    python = bin_in(check_venv, "python")

    subprocess.run([pip, "install", "--quiet", *[str(w) for w in wheels_to_install]], check=True)
    subprocess.run([python, "-c", f"import {workspace.import_name}"], check=True)

    print(
        f"Installed {own_wheels[0].name} (+ {len(wheels_to_install) - 1} local dependency "
        "wheel(s)) into a throwaway venv and confirmed it imports cleanly"
    )


if __name__ == "__main__":
    main()
