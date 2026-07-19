#!/usr/bin/env python
"""Post-integration-test phase (§2 row 11, "always(), never skipped" -
§7.4). MUST run even if integration-test failed - the Jenkinsfile/
ci-local wire this into an always()-equivalent block, not conditioned on
integration-test's own exit code."""

from workspace_hook import run_workspace_hook

if __name__ == "__main__":
    run_workspace_hook("post_it.py", "Cleaning up integration test stage")
