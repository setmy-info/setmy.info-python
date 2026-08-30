# `setmy-info-demo-module-c`

Module C - depends on modules a and b. Import name `demo_module_c`.

```sh
python -m demo_module_c                              # http://127.0.0.1:48021/ under the local profile
python -m demo_module_c --smi-profiles ci --smi-server-port 9000
SMI_LOG_LEVEL=warning python -m demo_module_c
```

Configuration lives in `src/demo_module_c/resources/application*.yaml` and is read through
`smi_commons` (`demo_module_c.config()`); the `web/` page is served by the module's own endpoint.
Tests: `test/unit` (in-process), `test/integration` (public API, configuration files, environment),
`test/e2e` (a real request against the running instance `scripts/pre_e2e_test.py` brings up).
