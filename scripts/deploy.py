#!/usr/bin/env python
"""Deploy phase (§2 row 21, "gate, prepared-not-executed by default" -
§10.4). Direct mirror of ``tools/deploy.js``: same DEPLOY_TARGET
validation, same descriptor shape, same "prepared-not-executed" default
status - there's no real target infrastructure to deploy to yet, same as
the JS side."""

from __future__ import annotations

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from workspace_utils import ROOT_DIR, ensure_directory, get_workspace_info

# The only valid deploy targets: the ADR-0041 canonical environments
# something real gets deployed TO. `local` and `ci` are deliberately not
# deployable (you don't deploy to a developer machine or to the build
# environment itself), same rigor as profile_utils.py applies to
# build/resource profiles.
DEPLOY_TARGETS = ["dev", "test", "prelive", "live"]


def main() -> None:
    target = os.environ.get("DEPLOY_TARGET")

    if not target or target not in DEPLOY_TARGETS:
        sys.exit(
            f'Missing or invalid DEPLOY_TARGET "{target or ""}". Set DEPLOY_TARGET to '
            f"one of (ADR-0041): {', '.join(DEPLOY_TARGETS)}. "
            "Example: DEPLOY_TARGET=dev python scripts/deploy.py"
        )

    workspace = get_workspace_info(Path.cwd())
    deployment_dir = ROOT_DIR / ".deploy" / workspace.dist_name / target
    descriptor_path = deployment_dir / "deploy.json"

    ensure_directory(deployment_dir)

    descriptor = {
        "distName": workspace.dist_name,
        "version": workspace.version,
        "target": target,
        "generatedAt": datetime.now(UTC).isoformat(),
        "artifacts": {"packageDir": f".artifacts/{workspace.dist_name}"},
        "deployment": {
            "strategy": "install-wheel",
            # Always "prepared-not-executed" for now: there's no real
            # target infrastructure to deploy to yet. This descriptor is
            # what a future real deploy step would consume once one exists.
            "status": "prepared-not-executed",
        },
    }

    descriptor_path.write_text(json.dumps(descriptor, indent=2) + "\n", encoding="utf-8")
    print(f'Prepared deployment descriptor for target "{target}" at {descriptor_path}')


if __name__ == "__main__":
    main()
