# setmy.info-python

Monorepo for Python modules, libraries, applications and API-s.

A plain **Python 3.14+ / `venv` / `pip`** multi-package repository: every package under `packages/`
is independently publishable to PyPI and independently runnable; all have one version. There
is no build system on top of Python's own - the commands below are the ones any Python developer
already knows, and the tooling is one pinned tool per job (`pyproject.toml` dependency groups,
locked into `pylock.toml`). Tests use the standard library's `unittest`.

## Packages

- `commons` (PyPI `setmy-info-commons`, import `smi_commons`) - **not a demo**: the real, reusable
  library of this repo, Spring Boot style layered application configuration. The Python row of
  `clj-commons` / `python-commons` / `setmy.info-elixir`'s `commons` - see "Application
  configuration" below.
- `demo_module_a` (`setmy-info-demo-module-a`) - base module, no local dependencies
- `demo_module_b` (`setmy-info-demo-module-b`) - base module, no local dependencies
- `demo_module_c` (`setmy-info-demo-module-c`) - depends on `a` and `b`
- `demo_module_d` (`setmy-info-demo-module-d`) - depends on `c`, the deepest node in the demo graph

Each demo module is a real running instance: `python -m demo_module_<x>` serves the module's own
`web/index.html` on its configured port (`48001`/`48011`/`48021`/`48031` for a/b/c/d, from each
module's bundled `resources/application.yaml`). Every package is a `src/` layout with
`pyproject.toml` (PEP 621, `setuptools` backend, pinned), its configuration and web page shipped
inside the wheel as package data.

## Getting started

```sh
python3 -m venv .venv                 # python3 must be 3.14+ (python3.14 -m venv .venv otherwise)
source .venv/bin/activate             # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r pylock.toml            # the locked third-party set: runtime deps + tooling, hashes verified
pip install --no-deps -e packages/commons -e packages/demo_module_a -e packages/demo_module_b -e packages/demo_module_c -e packages/demo_module_d
python -m unittest discover -s packages/commons/test/unit
python -m demo_module_a               # http://127.0.0.1:48001/
```

Formatting is a **local** concern: `ruff format .` rewrites the files, CI only verifies with
`ruff format --check .` (a reformat in CI would leave changes in the Jenkins workspace that are
never committed). Turn on format-on-save in your editor, or add a pre-commit hook:

```sh
printf '#!/bin/sh\nruff format --check . && ruff check .\n' > .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
```

## Dependencies: `pyproject.toml` + `pylock.toml`, no `requirements.txt`

The root `pyproject.toml` carries the **dependency groups** (PEP 735): `runtime` pins the packages'
runtime dependencies once for the whole repository (the Maven dependencyManagement/BOM role - each
package's own `pyproject.toml` declares only a floor, `PyYAML>=6.0`), and `dev` adds the tooling.
`pylock.toml` (PEP 751) is the lock `pip lock --group dev` resolves from them, with hashes, and is
what gets installed:

```sh
pip lock --group dev                  # re-lock after changing a group or a package's dependencies; commit pylock.toml
pip install -r pylock.toml
pip install --no-deps -e packages/commons -e packages/demo_module_a ...   # this repo's packages, editable
pip check                             # the lock and the packages' own floors still agree
```

The lock cannot carry this repository's own packages - pip refuses an editable entry inside a hashed
lock - so they are installed editable on top, `--no-deps` because the lock already holds everything
they need. Two things worth knowing: pip's `pip lock` and `pip install -r pylock.toml` are marked
experimental (pip 25.1+; this repo uses pip 26), and the lock is resolved for the platform it was
made on (Linux, CPython 3.14 wheels) - another platform gets its own `pylock.<name>.toml`. A
`requirements.txt` is not part of the setup; generate one when a specific need calls for it.

## Application configuration (`commons` / `smi_commons`)

Module names, function names and argument order are kept one-to-one with `python-commons`
(`smi_python_commons.config.application`) and the Elixir row (`SetmyInfo.Commons.Config.*`):

| `smi_commons`           | python-commons / Elixir                          |
|-------------------------|--------------------------------------------------|
| `smi_commons.config`    | `config.application` / `Config.Application`      |
| `smi_commons.constants` | `config.constants` / `Config.Constants`          |
| `smi_commons.overrides` | *(python-commons has none)* / `Config.Overrides` |
| `smi_commons.strings`   | `string.operations` / `String.Operations`        |

### Overload order

Each layer overrides the one above it:

1. `application.{json,yml,yaml}` from each config path, in order (`./resources`, `./test/resources`
   by default; an application passes its own, the demo modules pass their bundled `resources/`)
2. `application-<profile>.{json,yml,yaml}` for each active profile
3. optional files from `SMI_OPTIONAL_CONFIG_FILES`, then from `--smi-optional-config-files`
4. `${ENV_VAR}` placeholders inside those files, resolved *before* parsing, so `port: ${PORT}` with
   `PORT=8080` yields the integer `8080`
5. environment variables - `SMI_SERVER_PORT` overrides `smi.server.port`
6. CLI options - `--smi-server-port 9090` overrides both

```sh
SMI_SERVER_PORT=9090 python -m demo_module_a --smi-profiles dev --smi-server-port 9091
python -m smi_commons --smi-config-paths packages/commons/test/resources --smi-profiles dev   # resolved config as JSON
```

Files merge **deeply**. `local` is the default active profile (ADR-0041's developer-machine
environment); `SMI_PROFILES` replaces the list, `--smi-profiles` replaces it again. Environment and
CLI can only override *existing* leaf keys under the `smi` root, and an override is coerced to the
type of the value it replaces (`port: 8080` stays an `int`, `secure: false` a `bool`, a list splits
on commas). Profile names follow ADR-0041 / ADR-0042: `local`, `dev`, `ci`, `test`, `prelive`,
`live`.

## Tests

Three tiers, kept strictly apart by directory - `test/unit/`, `test/integration/`, `test/e2e/` in
every package - and run one tier at a time with the standard library:

```sh
python -m unittest discover -s packages/commons/test/unit          # one package, one tier
for p in packages/*; do python -m unittest discover -s "$p/test/unit" || break; done
```

One `unittest discover` per package: each package's test modules are top-level modules named after
the package (`test_demo_module_a.py`), so one process per package is what keeps them apart, and the
log names what failed.

- `test/unit/` - fast, in-process, no files, no environment, no network
- `test/integration/` - the public API surface, configuration files, environment variables
- `test/e2e/` - the package driven end to end; for each demo module a real HTTP request against
  its own running instance

### Integration and e2e run against real running instances

The integration and e2e tiers are bracketed by **pre and post steps** - the shape of Maven
failsafe's `pre-integration-test` / `integration-test` / `post-integration-test`, without Maven:

```sh
python scripts/pre_e2e_test.py                                        # pre step: today it starts every demo module as python -m <module>
for p in packages/*; do python -m unittest discover -s "$p/test/e2e" || break; done
python scripts/post_e2e_test.py                                       # post step: idempotent cleanup - run it after a failed tier too
```

`scripts/pre_integration_test.py` / `pre_e2e_test.py` and their `post_*` counterparts are the
places to add whatever a tier needs before and after it; today they call `scripts/servers.py`'s
`start_all()` / `stop_all()`, which reads each module's port the way the module itself does (`<module>.config()`), stops
whatever an aborted run left behind, starts each instance (pid and
log under `build/servers/`) and waits until every port answers. What the e2e tier exercises is therefore the
running program - what gets deployed - not code hosted inside the test runner. `SMI_PROFILES=ci`
in the environment makes both the instances and the tests use the `ci` profile, which is what CI
does.

## Quality and reports

| Command                                              | Tool      | What                                                                                                                                                                                                                                                    |
|------------------------------------------------------|-----------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `ruff format --check .`                              | ruff      | formatting (gate)                                                                                                                                                                                                                                       |
| `ruff check .`                                       | ruff      | lint, imports, modernisation, security patterns (`S` rules; gate)                                                                                                                                                                                       |
| `python -m compileall -q packages scripts`           | stdlib    | every file byte-compiles (gate)                                                                                                                                                                                                                         |
| `coverage run --append -m unittest discover -s ...`  | coverage  | run a tier under coverage; tiers accumulate into one `.coverage`                                                                                                                                                                                        |
| `coverage report` / `coverage html`                  | coverage  | **test coverage** over all three tiers, fails below 90 % (`pyproject.toml`); HTML in `reports/coverage/`                                                                                                                                                |
| `pip-audit --skip-editable`                          | pip-audit | **dependency vulnerability check** against the PyPI advisory database (gate) - the OWASP dependency-check of this row; `--skip-editable` skips only this repo's own unpublished packages. JSON report with `-f json -o reports/security/pip-audit.json` |
| `pdoc -o reports/docs smi_commons demo_module_a ...` | pdoc      | **API documentation** as HTML, from the docstrings, `reports/docs/`                                                                                                                                                                                     |
| `pip list --format=freeze`                           | pip       | the resolved dependency list, `reports/dependencies.txt`                                                                                                                                                                                                |

Everything under `reports/` is archived by CI. Nothing here modifies files.

## Version

```sh
smi-current-version                   # the version now
git next-version minor                # or major, patch: a git flow feature branch, committed and pushed
smi-new-version 1.1.0                 # only the files
```

The commands are from `setmy-info-scripts` and need `git flow init` once for the `git` one. The files are in
`src/main/sh/build/.new-version`: the `pyproject.toml` of every package.

## Packaging, publishing, deploying - one wheel per package

```sh
pip wheel --no-deps --wheel-dir dist packages/commons        # one wheel per package into dist/
twine check dist/*.whl                                        # metadata is valid for PyPI
twine upload dist/setmy_info_*.whl                            # master builds only, needs TWINE_PASSWORD (a PyPI API token)
```

Deploying means installing the wheels into a fresh virtual environment on the target -
`pip install --find-links dist setmy-info-demo-module-d` resolves `c`, `b`, `a` and `commons`
from `dist/` and PyYAML from PyPI - and running `python -m <module>` there with `SMI_PROFILES`
set to the target environment. Real target hosts are not wired up yet; CI proves the
installation into `build/deploy/<env>/`.

## CI

`Jenkinsfile` is `jenkinsfile-starter`'s Jenkinsfile (1.2.0) - same stages, steps and comments -
with the plain commands from this README inserted under the matching placeholders. The venv is put
on `PATH` in the `environment` block (`${WORKSPACE}/.venv/bin`), so every step is the same
`pip` / `python` / `coverage` / `ruff` / `pip-audit` / `pdoc` / `twine` command a developer types
in an activated shell; `SMI_PROFILES=ci` is set there too. Publish/Release runs `twine upload`
on `master` (PyPI has no snapshot channel); each Deploy stage installs the wheels into a fresh
venv under `build/deploy/<env>/`; `post` stops leftover instances and archives `dist/`, `reports/`
and the instance logs.

### Hotfix branches (`hotfix*`)

A `hotfix*` branch - branched from `master`, one fix, quick review - runs the exact same
Inspection → Build path as every other branch (all test tiers, quality, packaging), is not
published (only `master` publishes), and deploys to `test` and `prelive` (`HOTFIX_TO_TEST` /
`HOTFIX_TO_PRELIVE`). It never deploys `dev` or `live` and never tags - merging it to `master` is
what does that, through the normal master build.
