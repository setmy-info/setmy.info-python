# `setmy-info-demo-module-d`

Module D - depends on module c, the deepest node of the demo graph. Import name `demo_module_d`.

```sh
python -m demo_module_d                              # http://127.0.0.1:48031/ under the local profile
python -m demo_module_d --smi-profiles ci --smi-server-port 9000
SMI_LOG_LEVEL=warning python -m demo_module_d
```

Configuration lives in `src/demo_module_d/resources/application*.yaml` and is read through
`smi_commons` (`demo_module_d.config()`); the `web/` page is served by the module's own endpoint.
Tests: `test/unit` (in-process), `test/integration` (public API, configuration files, environment),
`test/e2e` (a real request against the running instance `scripts/pre_e2e_test.py` brings up).
