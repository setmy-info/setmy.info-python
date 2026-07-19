# `setmy-info-demo-module-c`

Depends on `setmy-info-demo-module-a` and `setmy-info-demo-module-b` - the §9.4 typed/untyped
coexistence proof: `c` is plain Python, `a` is plain Python, `b` is `mypy --strict`-checked, and
all three build/test/publish through the exact same lifecycle with no separate pipeline for the
typed one.

Same module-command shape as `a`/`b`, on port `48021`.
