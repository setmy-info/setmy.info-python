#!/usr/bin/env python
"""Integration test phase (§2 row 10, "gate"): tests against the built
artifact (for plain Python, the installed/importable package), not
source directly."""

from run_tests import run_phase_tests

if __name__ == "__main__":
    run_phase_tests("integration")
