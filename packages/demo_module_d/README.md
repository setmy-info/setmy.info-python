# `setmy-info-demo-module-d`

Depends on `setmy-info-demo-module-c`, the deepest node in the demo dependency graph
(`a`,`b` -> `c` -> `d`) - proves `bootstrap.py`'s topological editable-install order and
`run_workspaces.py`'s topological phase fan-out both handle a 2-level-deep chain, not just direct
dependencies.

Same module-command shape as `a`/`b`/`c`, on port `48031`.
