# `setmy-info-commons` (`smi_commons`)

Spring Boot style layered application configuration - the Python row of `clj-commons` /
`python-commons` / `setmy.info-elixir`'s `commons`, standard library plus PyYAML only.

```python
from smi_commons import Application

application = Application(sys.argv[1:])  # ./resources, ./test/resources by default
port = application.get("smi.server.port", 8080)
```

Overload order, each layer overriding the one above it:

1. `application.{json,yml,yaml}` from each config path, in order
2. `application-<profile>.{json,yml,yaml}` for each active profile (`local` by default;
   `SMI_PROFILES` replaces the list, `--smi-profiles` replaces it again)
3. optional files from `SMI_OPTIONAL_CONFIG_FILES`, then from `--smi-optional-config-files`
4. `${ENV_VAR}` placeholders inside those files, resolved before parsing
5. environment variables - `SMI_SERVER_PORT` overrides `smi.server.port`
6. CLI options - `--smi-server-port 9090` overrides both

Only *existing* keys under the `smi` root are overridable, and an override takes the type of the
value it replaces. `python -m smi_commons --smi-profiles dev` prints the resolved configuration as
JSON.

Tests: `test/unit` (pure functions), `test/integration` (files, environment), `test/e2e` (the
library driven as a real command).
