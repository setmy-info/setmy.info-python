#!/usr/bin/env python
"""Package phase (§2 row 16, "gate"): produces the distributable
artifact - sdist + wheel via ``python -m build``, mirroring npm's
``npm pack``. Output goes to ``.artifacts/<dist-name>/`` at the repo
root, same convention as the JS side (``toArtifactDirectoryName``)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from workspace_utils import ROOT_DIR, ensure_directory, get_workspace_info, venv_bin


def main() -> None:
    workspace = get_workspace_info(Path.cwd())
    artifacts_dir = ROOT_DIR / ".artifacts" / workspace.dist_name

    ensure_directory(artifacts_dir)

    python = str(venv_bin("python"))
    subprocess.run(
        [python, "-m", "build", "--outdir", str(artifacts_dir)],
        cwd=workspace.path,
        check=True,
    )

    print(f"Packaged {workspace.dist_name}@{workspace.version} into {artifacts_dir}")


if __name__ == "__main__":
    main()
