# `setmy-info-demo-module-a`

Workspace module `a` is a base module in the monorepo lifecycle demo - no local dependencies.

### Module commands (run from this directory, venv already on PATH)

```sh
python ../../scripts/validate.py
python ../../scripts/build.py
pytest test/unit
python ../../scripts/package.py
DEPLOY_TARGET=dev python ../../scripts/deploy.py
```

### Static web example

`python ../../scripts/http_server.py start --port 48001 --directory web` starts the shared server
(port/directory also declared in this module's `pyproject.toml` under `[tool.server]`). Open
`http://127.0.0.1:48001/` to serve `web/index.html`. Stop it with
`python ../../scripts/http_server.py stop --port 48001`.

### Test lifecycle hooks

`pre-integration-test`/`post-integration-test`/`pre-e2e-test`/`post-e2e-test` auto-load
package-local hook files when present: `pre_it.py`, `post_it.py`, `pre_e2e.py`, `post_e2e.py`.
Module `a` starts the shared HTTP server before integration/e2e tests and stops it afterwards.
