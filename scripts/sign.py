#!/usr/bin/env python
"""Sign phase (§2 row 18, "gate if enabled"; §11.1). SHA-256 checksum
placeholder, explicitly not a real cryptographic signature - same
acceptable-but-labeled placeholder as the JS side, no reason to
over-deliver here relative to the reference implementation. Signs the
Package phase's actual output (the sdist + wheel under
.artifacts/<dist-name>/), not Build's import-smoke-check marker."""

from __future__ import annotations

import hashlib
from pathlib import Path

from workspace_utils import ROOT_DIR, ensure_directory, get_workspace_info


def main() -> None:
    workspace = get_workspace_info(Path.cwd())
    artifacts_dir = ROOT_DIR / ".artifacts" / workspace.dist_name
    signature_dir = ROOT_DIR / ".signatures" / workspace.dist_name

    if not artifacts_dir.exists():
        print(f"No packaged artifacts to sign for {workspace.dist_name} (run package first)")
        return

    ensure_directory(signature_dir)

    for artifact in sorted(artifacts_dir.iterdir()):
        if not artifact.is_file():
            continue

        digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
        signature_path = signature_dir / f"{artifact.name}.sha256"
        signature_path.write_text(f"{digest}  {artifact.name}\n", encoding="utf-8")
        print(f"Created {signature_path}")


if __name__ == "__main__":
    main()
