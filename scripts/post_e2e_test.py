#!/usr/bin/env python
"""Post-e2e-test phase (§2 row 12, "always(), never skipped" - §7.4)."""

from workspace_hook import run_workspace_hook

if __name__ == "__main__":
    run_workspace_hook("post_e2e.py", "Cleaning up e2e test stage")
