#!/usr/bin/env python
"""Pre-e2e-test phase (§2 row 12, same always()-cleanup shape as 9-11)."""

from workspace_hook import run_workspace_hook

if __name__ == "__main__":
    run_workspace_hook("pre_e2e.py", "Preparing e2e test stage")
