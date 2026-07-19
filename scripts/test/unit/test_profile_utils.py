"""Unit tests for profile_utils.py's canonical-profile validation - pure
in-process function calls."""

from __future__ import annotations

import pytest
from profile_utils import CANONICAL_PROFILES, require_canonical_profile, resolve_profile_arg


def test_accepts_every_canonical_profile():
    for name in CANONICAL_PROFILES:
        assert require_canonical_profile(name) == name


def test_rejects_missing_profile():
    with pytest.raises(ValueError, match="Missing profile"):
        require_canonical_profile(None)


def test_rejects_non_canonical_profile():
    with pytest.raises(ValueError, match="Invalid profile"):
        require_canonical_profile("staging")


def test_resolve_profile_arg_reads_flag():
    assert resolve_profile_arg(["--profile", "dev"]) == "dev"


def test_resolve_profile_arg_falls_back_to_env(monkeypatch):
    monkeypatch.setenv("BUILD_PROFILE", "ci")
    assert resolve_profile_arg([]) == "ci"
