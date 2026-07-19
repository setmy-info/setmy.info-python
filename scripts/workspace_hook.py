"""Runs an optional per-workspace hook file if present. Mirrors
``tools/workspace-hook.js``: given a hook filename and a stage label,
print the stage label, then - if the current workspace has that file -
dynamically import it and call its ``run(workspace)`` function.

Not runnable directly - imported by pre_integration_test.py etc.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

from workspace_utils import get_workspace_info


def run_workspace_hook(file_name: str, stage_label: str) -> None:
    workspace = get_workspace_info(Path.cwd())
    hook_path = workspace.path / file_name

    print(f"{stage_label} for {workspace.dist_name}", flush=True)

    if not hook_path.exists():
        return

    spec = importlib.util.spec_from_file_location(hook_path.stem, hook_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load hook file: {hook_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    run = getattr(module, "run", None)
    if callable(run):
        run(workspace)
