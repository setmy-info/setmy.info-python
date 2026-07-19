"""Unit tests for workspace_utils.py's topological sort - pure
in-process function calls, no subprocess, no filesystem beyond the
in-memory Workspace objects built here. Mirrors the JS side's
`tools/test/unit/workspace-utils.test.js` coverage of order + circular
-dependency detection."""

from __future__ import annotations

import pytest
from workspace_utils import Workspace, sort_workspaces_topologically


def make_workspace(name: str, deps: list[str]) -> Workspace:
    return Workspace(
        path=None,  # type: ignore[arg-type]
        dist_name=name,
        import_name=name.replace("-", "_"),
        version="1.0.0",
        pyproject={},
        local_dependencies=deps,
    )


def test_sorts_dependencies_before_dependents():
    a = make_workspace("a", [])
    b = make_workspace("b", [])
    c = make_workspace("c", ["a", "b"])
    d = make_workspace("d", ["c"])

    ordered = [w.dist_name for w in sort_workspaces_topologically([d, c, b, a])]

    assert ordered.index("a") < ordered.index("c")
    assert ordered.index("b") < ordered.index("c")
    assert ordered.index("c") < ordered.index("d")


def test_independent_workspaces_sort_alphabetically():
    ordered = [
        w.dist_name
        for w in sort_workspaces_topologically(
            [
                make_workspace("z", []),
                make_workspace("a", []),
            ]
        )
    ]

    assert ordered == ["a", "z"]


def test_circular_dependency_raises():
    a = make_workspace("a", ["b"])
    b = make_workspace("b", ["a"])

    with pytest.raises(RuntimeError, match="Circular"):
        sort_workspaces_topologically([a, b])
