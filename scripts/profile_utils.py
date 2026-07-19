"""ADR-0041/ADR-0042 canonical profile validation.

Mirrors ``setmy.info-js``'s ``tools/profile-utils.js`` one-to-one -
including staying pure (raises rather than exiting the process), so this
stays unit-testable in-process the same way.

Not runnable directly - imported by scripts/resources.py and anything
else that's profile-aware.
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml
from workspace_utils import ROOT_DIR

# The only allowed build-time/runtime profile names, per ADR-0041
# (environment name conventions) and ADR-0042 (runtime and build-time
# profile name conventions): profiles must be exactly the canonical
# environment list, one-to-one, no additional names for infra shape,
# feature state, tenant, debug mode, etc.
CANONICAL_PROFILES = ["local", "dev", "ci", "test", "prelive", "live"]


def require_canonical_profile(value: str | None) -> str:
    if not value:
        raise ValueError(
            "Missing profile. Pass --profile <name> or set BUILD_PROFILE. "
            f"Allowed values (ADR-0041/ADR-0042): {', '.join(CANONICAL_PROFILES)}."
        )

    if value not in CANONICAL_PROFILES:
        raise ValueError(
            f'Invalid profile "{value}". Only the ADR-0041 canonical environment '
            f"names are allowed as profiles (ADR-0042): {', '.join(CANONICAL_PROFILES)}."
        )

    return value


def resolve_profile_arg(argv: list[str]) -> str:
    from_flag = None

    if "--profile" in argv:
        flag_index = argv.index("--profile")
        if flag_index + 1 < len(argv):
            from_flag = argv[flag_index + 1]

    return require_canonical_profile(from_flag or os.environ.get("BUILD_PROFILE"))


def _read_profile_yaml(path: Path) -> dict:
    """YAML, not JSON: the real org precedent (python-commons ships a
    dedicated PyYAML dependency + yaml/ module; python-start-project's own
    environment config is application.yaml/application-dev.yaml) makes YAML
    the natural choice here, same "ecosystem choice, documented" territory
    requirements-rules.md §6.3 already carves out - JSON was the wrong
    default to reach for on the Python side specifically.
    """
    if not path.exists():
        return {}

    try:
        with path.open("r", encoding="utf-8") as handle:
            return yaml.safe_load(handle) or {}
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid profile YAML at {path}: {error}") from error


def resolve_profile_properties(profile: str, workspace_dir: Path) -> dict:
    """Root profiles/<name>.yaml provides shared defaults; an optional
    per-workspace profiles/<name>.yaml overrides/extends them - same
    layering as the JS side's Maven-parent-POM-vs-module-profile analogy.
    """
    properties = {
        **_read_profile_yaml(ROOT_DIR / "profiles" / f"{profile}.yaml"),
        **_read_profile_yaml(workspace_dir / "profiles" / f"{profile}.yaml"),
    }
    properties["profile"] = profile

    return properties
