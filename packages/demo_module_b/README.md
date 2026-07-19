# `setmy-info-demo-module-b`

Workspace module `b` is the **typed worked example** (§9): full type hints, `mypy --strict`
enforced during `validate` because this module (and only this module) has its own `[tool.mypy]`
table in `pyproject.toml`. No local dependencies.

### Module commands (run from this directory, venv already on PATH)

```sh
python ../../scripts/validate.py     # runs mypy --strict, since [tool.mypy] is present
python ../../scripts/build.py
pytest test/unit
python ../../scripts/package.py
```

### Static web example / test lifecycle hooks

Same shape as module `a`, on port `48011` instead of `48001` - see `pre_it.py`/`post_it.py`/
`pre_e2e.py`/`post_e2e.py`.
