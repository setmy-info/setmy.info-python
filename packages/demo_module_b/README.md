# `setmy-info-demo-module-b`

Module B - base module of the dependency demo, no local dependencies. Import name `demo_module_b`.

```sh
python -m demo_module_b                              # http://127.0.0.1:48011/ under the local profile
python -m demo_module_b --smi-profiles ci --smi-server-port 9000
SMI_LOG_LEVEL=warning python -m demo_module_b
```

Configuration lives in `src/demo_module_b/resources/application*.yaml` and is read through
`smi_commons` (`demo_module_b.config()`); the `web/` page is served by the module's own endpoint.
Tests: `test/unit` (in-process), `test/integration` (public API, configuration files, environment),
`test/e2e` (a real request against the running instance `scripts/pre_e2e_test.py` brings up).
