#!/usr/bin/env python
"""E2E test phase (§2 row 12, "e2e test"): §7.5 requires at least one
test here to make a real request against the running instance started
by pre-e2e-test, not just re-import the built code in-process."""

from run_tests import run_phase_tests

if __name__ == "__main__":
    run_phase_tests("e2e")
