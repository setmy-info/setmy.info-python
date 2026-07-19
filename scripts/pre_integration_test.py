#!/usr/bin/env python
"""Pre-integration-test phase (§2 row 9, "gate", always()-cleanup paired
with post_integration_test.py). Starts any process/server integration
tests need running - per-workspace via an optional pre_it.py hook."""

from workspace_hook import run_workspace_hook

if __name__ == "__main__":
    run_workspace_hook("pre_it.py", "Preparing integration test stage")
