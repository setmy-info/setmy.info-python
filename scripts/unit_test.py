#!/usr/bin/env python
"""Unit test phase (§2 row 8, "gate"): fast, no I/O, no network, no
filesystem beyond source under test. Run per-workspace via
run_workspaces.py; for the tooling's own unit tests see tooling_test.py."""

from run_tests import run_phase_tests

if __name__ == "__main__":
    run_phase_tests("unit")
