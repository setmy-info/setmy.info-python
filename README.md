# setmy.info-python

Monorepo for Python modules, libraries, applications and API-s.

This repo doubles as a **reference implementation**, the Python row of the same system
`setmy.info-js` (Node/npm) is the reference implementation of: a plain `venv` + `pip` multi-module
monorepo deliberately shaped to mirror the
[Maven default build lifecycle](https://maven.apache.org/guides/introduction/introduction-to-the-lifecycle.html#default-lifecycle),
each module independently versioned and separately publishable to PyPI. See **ADR-0045**
(software build lifecycles, in `setmy-info.github.io`) for the maintained phase-mapping table
across Maven / npm / Python / Elixir / Make, and `setmy.info-js/requirements-rules.md` for the
language-agnostic spec this implements one row of - that document is deliberately npm-source-free
in its normative text; only its explicitly-labeled §14 reference table is npm-specific.

Maven-closeness is a **soft rule**, same as the npm side: phase names/ordering are kept for the
context-switching savings, but where a 1:1 imitation would need a hack the Python ecosystem
doesn't naturally support, the natural Python way wins and the difference is documented ("Known
deliberate differences" below).

## Modules

- `setmy-info-demo-module-a` - base module `a` (import name `demo_module_a`)
- `setmy-info-demo-module-b` - base module `b`, **the typed worked example** (§9): full type
  hints, `mypy --strict` enforced during `validate` because (and only because) this module has
  its own `[tool.mypy]` table in `pyproject.toml`
- `setmy-info-demo-module-c` - depends on `a` and `b`; proves §9.4's typed/untyped coexistence
- `setmy-info-demo-module-d` - depends on `c`, the deepest node in the demo graph

Every module has a `web/` demo page, its own `[tool.server]` port, and its own
`pre_it.py`/`post_it.py`/`pre_e2e.py`/`post_e2e.py` hooks starting/stopping
`scripts/http_server.py` around integration/e2e tests - see "Test pyramid" below.

## Workspace tooling: plain `venv` + `pip`, not `uv`/Poetry

A deliberate choice (not a default): Python has no single dominant workspace manifest the way npm
does, and this repo uses the literal `python -m venv` + `pip install` the language-agnostic spec's
own reference table names, not a newer workspace-aware tool. Concretely:

- `scripts/bootstrap.py` creates one project-local `.venv` at the repo root, then a single
  `pip install -r requirements.txt` - org standard for this repo family (every sibling repo, e.g.
  `python-runner`, keeps one `requirements.txt` the same way). That file lists every `packages/*`
  member as an `-e` entry alongside the pinned dev tooling; pip resolves the whole set together in
  one pass, so the listing order doesn't need to be topological (verified against a deliberately
  reverse-ordered list) - unlike `scripts/run_workspaces.py`'s phase fan-out below, which still
  needs `scripts/workspace_utils.py`'s topo-sort for build/test/etc. order.
- Every `scripts/*.py` invocation in CI (`Jenkinsfile`, `ci-local/`) addresses `.venv/bin/python`
  explicitly, never bare `python` - a non-interactive shell has no reason to have this repo's venv
  "activated".
- `scripts/run_workspaces.py <phase>` fans a phase out across `packages/*` in topological order
  (reversed for `clean`), the Python equivalent of the npm side's `tools/run-workspaces.js`.

## Lifecycle

Run from the repository root, in order (assumes `.venv` already exists - run `bootstrap.py` with
the system `python3` first, everything after that uses `.venv/bin/python` explicitly):

```sh
python3 scripts/bootstrap.py                                     # venv create + pip install
.venv/bin/python scripts/run_workspaces.py clean
.venv/bin/python scripts/run_workspaces.py validate               # + mypy --strict for module b
.venv/bin/python scripts/format_check.py                          # or: format.py to auto-fix
.venv/bin/python scripts/lint.py
.venv/bin/python scripts/run_workspaces.py resources -- --profile <local|dev|ci|test|prelive|live>
.venv/bin/python scripts/run_workspaces.py build
.venv/bin/python scripts/tooling_test.py                          # build tooling's own tests, §7.7
.venv/bin/python scripts/run_workspaces.py test                   # unit tests
.venv/bin/python scripts/run_workspaces.py pre-integration-test
.venv/bin/python scripts/run_workspaces.py integration-test
.venv/bin/python scripts/run_workspaces.py post-integration-test
.venv/bin/python scripts/run_workspaces.py pre-e2e-test
.venv/bin/python scripts/run_workspaces.py e2e-test
.venv/bin/python scripts/run_workspaces.py post-e2e-test
.venv/bin/python scripts/run_workspaces.py coverage
.venv/bin/python scripts/security.py                              # pip-audit, --skip-editable
.venv/bin/python scripts/run_workspaces.py verify
.venv/bin/python scripts/run_workspaces.py package                # sdist + wheel
.venv/bin/python scripts/sbom.py
.venv/bin/python scripts/run_workspaces.py sign
.venv/bin/python scripts/run_workspaces.py install-local           # repurposed - see below
.venv/bin/python scripts/run_workspaces.py publish                 # twine check, dry-run by default
DEPLOY_TARGET=dev .venv/bin/python scripts/run_workspaces.py deploy   # dev|test|prelive|live
.venv/bin/python scripts/run_workspaces.py site
.venv/bin/python scripts/aggregate_site.py
```

This whole sequence has been run clean, end to end, on this machine (Linux, Python 3.12), across
the full mixed typed/untyped module graph, including the real HTTP e2e requests. See `report.md`
for the bugs that surfaced while verifying it and how they were fixed.

`Jenkinsfile` runs this same sequence in CI, migrated from the org's `jenkinsfile-starter`
template - same stage skeleton as `setmy.info-js`'s own `Jenkinsfile` (Inspection → Preparation →
Build → E2E → Quality/reporting → System/Acceptance → Package → Publish → Deploy → Tag), same
branch-gated Publish/Deploy pattern (`master` / `devel*` / `release*`, with per-environment
`*_TO_*` deploy flags). No GitHub Actions workflow this time - `setmy.info-js`'s `ci.yml` was
deleted after repeated DAG-scheduling bugs (see that repo's `report.md`); `Jenkinsfile` and
`ci-local/` are the working CI here.

### Emulating CI locally, without Jenkins

`ci-local/` runs the exact same commands the `Jenkinsfile` runs, in the same order, as plain POSIX
`sh` scripts - same shape as `setmy.info-js`'s `ci-local/`:

```sh
ci-local/run.sh                    # picks the case from the current git branch
ci-local/run.sh some-branch-name   # or pass a branch name explicitly

ci-local/feature-branch.sh   # Inspection..Package only, nothing branch-gated
ci-local/devel-branch.sh     # + Publish/Snapshot, Deploy/dev, Deploy/test
ci-local/release-branch.sh   # + Deploy/dev, Deploy/test, Deploy/prelive (no Publish - see below)
ci-local/master-branch.sh    # + Publish/Release, Deploy/live, Tag
```

All four cases have been run against this repo and pass clean. `release-branch.sh` faithfully
reproduces the same real quirk `setmy.info-js`'s equivalent has: a `release*` branch name doesn't
match either Publish `when` condition (`Release` needs `branch 'master'` exactly, `Snapshot` needs
`startsWith('devel')`), so real Jenkins runs no Publish stage at all on a release branch, and
neither does this script.

## Publish / Deploy (prepared, not wired to a real target yet)

`scripts/publish.py` resolves a PEP 440 version suffix from the current branch (`master` → the
plain declared version, `release*` → `rcN`, `devel*` → `.devN`, N a UTC timestamp - PyPI has no
npm-style dist-tags, this is the standard equivalent) and defaults to `twine check` (validates the
built dist without uploading - twine has no native `--dry-run` flag, verified rather than assumed)
unless `PUBLISH_EXECUTE=true` is set, in which case it calls `twine upload` for real. Nothing in
`Jenkinsfile`/`ci-local/` sets that flag.

`scripts/deploy.py` requires `DEPLOY_TARGET` to be one of `dev`/`test`/`prelive`/`live` and writes
a `.deploy/<dist-name>/<target>/deploy.json` descriptor with `status: "prepared-not-executed"` -
same as `setmy.info-js`, no real target infrastructure exists yet.

### `install-local`, repurposed

`setmy.info-js/report.md` flags its own `install-local` as a Maven-ism with no real npm effect
(sibling packages are already linked). This is that repurposing, done directly here: it installs
the *packaged* wheel (Package's actual output, not the editable dev install) into a disposable,
throwaway venv - along with every transitive local-dependency wheel already built, so a module
like `d` (which needs `a`, `b`, `c`) resolves entirely from local files, no PyPI lookup - and
confirms it imports cleanly standalone. This catches a packaging bug (missing package data, a
wrong file list) an editable install can silently mask, since editable installs point straight at
source and never exercise the wheel's own file-inclusion rules. Found and fixed exactly this kind
of bug while building it - see `report.md`.

## Test pyramid

- `test/unit/test_*.py` - fast, in-process, against the installed package
- `test/integration/test_*.py` - against the public API surface only (`__init__.py`'s exports),
  simulating an external consumer - see "Known deliberate differences" for why this, not
  "against the built artifact", is the meaningful distinction in a language with no bundle step
- `test/e2e/test_*.py` - same public-API-only constraint, **and** at least one test per module
  makes a real HTTP request against a real running instance (§7.5) started by
  `pre_it.py`/`pre_e2e.py` via `scripts/http_server.py` (stdlib `http.server`, no framework
  dependency)

`scripts/test/unit/` and `scripts/test/integration/` are the build tooling's own tests (§7.7),
split the same unit-vs-integration way as the modules being built - `test_workspace_utils.py`/
`test_profile_utils.py` are pure in-process calls; `test_http_server.py` spawns the real server as
a subprocess and makes a real request against it. Run via `scripts/tooling_test.py`.

## Site (reports)

`scripts/run_workspaces.py site` generates a per-module report site under
`packages/<module>/site/`, linking:

- API docs (`pdoc`) - `site/docs/`
- Lint report (`ruff check --output-format=json`, rendered) - `site/lint/`
- Coverage report (`coverage html`) - `site/coverage/`
- Security report (`pip-audit`), SBOM (`cyclonedx-py`), and dependency tree (`pipdeptree`) - all
  **shared across every module**, not per-module: this repo has one shared `.venv`, not one
  environment per package the way npm workspaces' nested `node_modules` gives you, so there's
  exactly one dependency graph to describe, not four identical-looking copies of the same report

`scripts/aggregate_site.py` builds the root `site/index.html` linking every module's own site.

## Known deliberate differences from `setmy.info-js` / Maven

Not everything maps 1:1, same "soft rule" territory as the npm side:

- **Build (§2 row 7) is a documented no-op-plus-smoke-check, not a transpile/bundle step.** Plain
  Python has no compile phase - source *is* the distributable artifact. What Build legitimately
  still does: an import-time smoke check (catches a `SyntaxError` before test collection would)
  and writes `dist/build-info.json`, which `verify.py` then confirms exists - giving Verify
  something concrete to check, the same relationship the npm side's `verify.js` has to `build.js`.
- **Integration/e2e tests exercise the same installed package as unit tests**, not a separately
  "built" artifact - there's no meaningful equivalent of esbuild's `dist/index.js` differing from
  `src/index.js` in plain Python. The real, kept distinction: integration/e2e tests only call the
  public API re-exported from `__init__.py`, the same contract an external consumer of the
  installed package gets, never reaching into a submodule's internals the way a unit test may.
- **`security.py`, `sbom.py`, and the dependency-tree report are root-level, not per-module** - see
  "Site (reports)" above; a consequence of the plain-venv choice, not an oversight.
- **SBOM uses a real generator (`cyclonedx-py`)**, one step more real than `setmy.info-js`'s own
  hand-rolled-JSON placeholder, since a real CycloneDX generator exists for Python.
- **Sign** is still a SHA-256 checksum placeholder, explicitly not a real signature - same as the
  npm side, no reason to over-deliver here relative to the reference implementation.
- **Publish/Deploy** stay in "prepared, not executed" mode until real registry credentials/target
  infrastructure exist - required by the spec itself (§10), not a gap.
