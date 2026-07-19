#!/usr/bin/env python
"""SBOM phase (§2 row 17, "report"). Root-level, not per-workspace: like
security.py, this repo's plain-venv-not-uv-workspace choice means there
is exactly one resolved dependency environment to describe, not one per
package - a real CycloneDX generator (`cyclonedx-py`, §11.2 - one step
more real than the JS side's hand-rolled-JSON placeholder, since a real
generator exists for Python) scanning the shared .venv produces one
SBOM covering every workspace member together. Every module's site.py
links to this same file, with that reasoning noted inline rather than
faking four identical-looking per-module SBOMs."""

from __future__ import annotations

import subprocess

from workspace_utils import ROOT_DIR, VENV_DIR, ensure_directory, venv_bin

SBOM_PATH = ROOT_DIR / ".artifacts" / "sbom.json"

if __name__ == "__main__":
    ensure_directory(SBOM_PATH.parent)

    subprocess.run(
        [
            str(venv_bin("cyclonedx-py")),
            "environment",
            str(VENV_DIR),
            "--output-format",
            "JSON",
            "--output-file",
            str(SBOM_PATH),
        ],
        cwd=ROOT_DIR,
        check=True,
    )

    print(f"Created {SBOM_PATH}")
