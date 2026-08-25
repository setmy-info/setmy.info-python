# setmy.info-python — build report

Date: 2026-07-19

## Scope

Built this repo from a bare scaffold (`README.md`, `LICENSE`, `.gitignore` only) into a working
second reference implementation of the language-agnostic build system specified in
`setmy.info-js/requirements-rules.md` and ADR-0045 - the Python row, alongside the existing npm
row. Four demo modules (`a`, `b` standalone - `b` typed via `mypy --strict`; `c` depends on `a`+`b`;
`d` depends on `c`), every phase in requirements-rules.md §2, a `Jenkinsfile` + `ci-local/`
mirroring `setmy.info-js`'s CI shape exactly, in one pass per the approved plan (plain `venv` +
`pip`, not `uv`/Poetry - user's explicit choice; full parity, not a staged MVP).

Every phase was actually run, not just written - `./ci-local/run.sh` was exercised for all four
branch cases (`develop`, `master`, `release-1.0.0`, a feature branch) and passed clean. The bugs
below were all caught this way: by running the thing, the same discipline `setmy.info-js/report.md`
follows throughout its own history.

## Bugs found and fixed while verifying

1. **Three `requirements-dev.txt` version pins didn't exist on PyPI** (`cyclonedx-bom==6.2.1`,
   `pipdeptree==2.29.1` - both picked without checking available versions first). Fixed by
   checking `pip index versions` and pinning to the actual latest (`7.3.0`, `2.30.0`
   respectively) before the first bootstrap even completed.
2. **`pytest==8.4.2` (the originally-pinned version) has a real known vulnerability**,
   PYSEC-2026-1845, caught by `security.py` itself once it was working (see item 3) - not
   hypothetical, `pip-audit` found it for real. Fixed by bumping to `9.1.1` and re-running the
   full unit/tooling test suite to confirm nothing in the pytest 8→9 jump broke.
3. **`security.py`'s `pip-audit` call failed on every run, unconditionally**, because every
   `packages/*` member is installed editable and pip-audit tries to look those up on PyPI by
   default ("not found on PyPI" / "distribution marked as editable"). Fixed with
   `--skip-editable`. That then collided with `--strict` (which fails the whole audit on anything
   it "couldn't audit" - including packages just told to skip) - both behaviors verified by
   actually running the combinations, not assumed from the flag names. Fixed by dropping
   `--strict`; a real vulnerability finding already exits non-zero without it.
4. **`install_local.py` only worked for modules with zero local dependencies.** For `demo_module_c`
   (depends on `a`+`b`), the throwaway venv it creates is genuinely empty, so `pip install
   <c's wheel>` tried to resolve `setmy-info-demo-module-a`/`-b` from PyPI and failed outright -
   caught by actually running `install-local` for module `c`, not anticipated in advance. Fixed
   by walking `Workspace.local_dependencies` transitively (same graph `bootstrap.py`'s topo-sort
   uses) and installing every already-packaged local dependency wheel alongside the module's own
   in one `pip install` call - verified afterward that module `d` (three transitive local deps)
   picks up all three.
5. **`publish.py` globbed everything in the artifacts directory**, not just distribution files -
   `install_local.py` leaves an `install-check-venv/` directory alongside the wheel/sdist, and
   `twine check` errors out (`InvalidDistribution`) on a non-distribution path in that list. Caught
   by running `publish` after `install-local` in the real Jenkinsfile stage order, not in
   isolation (running phases in isolation would have missed this - the two scripts' outputs only
   collide when run in the sequence CI actually uses). Fixed by narrowing the glob to `*.whl` and
   `*.tar.gz`.
6. **`docs.py` originally used stdlib `pydoc`, not the third-party `pdoc`** - functional but dated
   output, and not what ADR-0045's Python column actually anticipated for this row. Prompted by a
   direct question mid-build about whether the chosen tools were modern-but-stable rather than
   reflexively picked; swapped to `pdoc` (16 major versions, actively maintained, matches the ADR).
   Also caught and removed a genuinely dead dependency in the same pass: `pytest-cov` was pinned
   in `requirements-dev.txt` but never actually invoked (`coverage.py` is driven directly instead)
   - same category of finding as the JS side's own flagged unused `webpack`/`webpack-cli`.
7. **`.gitignore` was missing `.artifacts/`, `.deploy/`, `.signatures/`, and per-module `site/`
   directories** - the Python GitHub-template `.gitignore` this repo started from only had an
   *anchored* `/site` rule (mkdocs' own convention: root-only), which doesn't match
   `packages/<module>/site/`. The exact same gap `setmy.info-js/report.md` documents finding and
   fixing early in its own history (item 5 there) - caught here by running `git status` after a
   full lifecycle pass and seeing four categories of generated output show up as untracked, not
   anticipated from reading the npm side's fix in advance. Fixed with the identical unanchored
   `.artifacts/`/`.deploy/`/`.signatures/`/`site/` block.

## Verified working, end to end

Ran the full sequence from `README.md` (bootstrap → clean → validate → format:check → lint →
resources → build → tooling_test → unit/integration/e2e tests → coverage → security → verify →
package → sbom → sign → install-local → publish dry-run → deploy → site → aggregate_site) with a
clean venv, across all four modules, on Linux/Python 3.12 - no errors after the fixes above,
100% unit-test coverage on all four modules (no test-writing shortcut, the demo modules are just
small enough that full coverage was the natural result, not a target aimed for). E2E tests
confirmed making real HTTP requests against a real running `scripts/http_server.py` instance for
every module, not just re-importing the built code (§7.5).

`./ci-local/run.sh <branch>` was run for all four branch cases and passed clean:

- `develop` → Inspection..Package, Publish/Snapshot (dry-run, version suffix `1.0.0.devN`),
  Deploy/dev, Deploy/test.
- `master` → Inspection..Package, Publish/Release (dry-run, plain version `1.0.0`, no suffix),
  Deploy/live, Tag.
- `release-1.0.0` → Inspection..Package, Deploy/dev, Deploy/test, Deploy/prelive, **no Publish** -
  confirmed this matches the Jenkinsfile's actual `when` logic (neither Publish branch matches
  `release*`), not a bug in the emulation, same as the npm side's documented quirk.
- A feature branch → Inspection..Package only, nothing branch-gated ran.

Also re-ran the whole sequence a second time from a **genuinely clean slate** (`.venv`,
`.artifacts/`, `.deploy/`, `.signatures/`, `site/`, every `dist/`/cache directory deleted, not
just `scripts/run_workspaces.py clean`) to rule out any hidden dependency on leftover state from
earlier verification passes - same result, clean pass. This second run also happened to use
`/opt/python/bin/python3` (3.14.4) rather than `/usr/bin/python` (3.12.13, used for the first
pass) as the venv's interpreter, since this machine has both on PATH with different precedence for
`python` vs `python3` and `Jenkinsfile`/`ci-local` both invoke `python3` explicitly (the more
portable POSIX-standard name). Worth knowing, not a bug: `bootstrap.py` uses `sys.executable`
(whatever invoked it), so the venv's actual Python version depends on the caller's environment,
same as `npm ci` picking up whatever `node` is on PATH - and this repo's `requires-python =
">=3.12"` was satisfied and everything passed under 3.14 too, which is a good sign, not a
coincidence to rely on going forward without re-checking.

## Design decisions worth recording (not bugs, but real judgment calls)

- **Plain `venv` + `pip`, not `uv`** - user's explicit choice over the (arguably easier) `uv`
  workspace option, to match requirements-rules.md's literal "venv + pip" reference wording. Means
  `bootstrap.py` has to do its own topological editable-install ordering by hand (§5.3) rather than
  getting it from a workspace-aware tool.
- **`packages/` as the directory name, not something more "Python-native"** - asked about
  mid-build. Kept deliberately: modern Python workspace tooling (`uv`, Hatch) that added
  workspace support converged on `packages/` too, and requirements-rules.md §1.2's whole point is
  keeping structure name-parity across language ports.
- **`is_typed` opt-in via `[tool.mypy]` presence**, exactly mirroring the npm side's
  `tsconfig.json`-presence check for TypeScript - one module (`b`) typed, three untyped, all
  through the same `validate`/`build`/`test` invocations with no separate pipeline (§9.4).
- **PyPI package naming**: `setmy-info-demo-module-a` (dist name, PyPI has no npm scopes) /
  `demo_module_a` (import name) - `workspace_utils.py` derives the import name from the dist name
  by regex, not a second hand-maintained mapping.
- **All ruff `S603` (subprocess-call) findings disabled globally, with reasoning recorded in
  `pyproject.toml`** - 44 occurrences, all legitimate (every `scripts/*.py` file's whole job is to
  shell out to venv binaries with hardcoded argument lists), same "disable the specific noisy rule,
  not the whole tool" call (§12.2) the npm side made for `detect-non-literal-fs-filename`.

## Open items (not resolved here - resolve explicitly, don't inherit silently)

- Real publish (`PUBLISH_EXECUTE=true`) and real deploy: blocked on actual PyPI credentials and
  actual target infrastructure existing, not a design question - same as the npm side's §15.
- Mutation testing: `Jenkinsfile`/`ci-local` both carry a placeholder for this (`mutmut` would be
  the natural choice) - not wired in.
- System/Acceptance stages are placeholders, same as the npm side - no test tier exists yet for
  either.

## What more can be done: `python-commons`, `python-runner`, `python-start-project`

Date: 2026-07-19

Read-only pass (no code moved) over three more sibling repos, real candidates to eventually move
into this skeleton -
`/home/has/sources/components/setmy.info/submodules/{python-commons,python-runner,python-start-project}`
- same treatment as `setmy.info-js/report.md`'s review of `setmy-info-less`/`angular-start-project`/
the `js-api-extend` family.

**A real, exact-pinned three-repo dependency chain**: `python-commons` (`smi_python_commons`,
currently `0.4.0`) ← `python-runner` (`smi_python_runner`, pins `smi-python-commons==0.4.0`
exactly) ← `python-start-project` (pins `smi-python-runner==1.3.0`). All three still use legacy
`setup.py`/`setuptools.setup()`, not PEP 621 `pyproject.toml` - migrating them in would mean
converting packaging style, not just moving files.

**A real bug, found by reading, not run**: `python-start-project/setup.py`'s `install_requires`
list is missing commas between every entry:

```python
install_requires=[
    "smi-python-runner==1.3.0"
    "Flask==3.0.0"
    "Werkzeug==3.0.0"
    "gunicorn==21.2.0"
    "gevent==23.9.1"
],
```

Adjacent string literals with no comma between them are a single concatenated Python string, not
five list entries - this `install_requires` is actually
`["smi-python-runner==1.3.0Flask==3.0.0Werkzeug==3.0.0gunicorn==21.2.0gevent==23.9.1"]`, one
unparseable requirement specifier, not five real ones. `pip install .` against this `setup.py`
would fail outright, or at minimum silently never install Flask/Werkzeug/gunicorn/gevent as
declared dependencies. Not fixed here (read-only review, as asked) - flagged for whoever picks
this repo up next.

**A second, quieter version-drift finding**: `python-start-project/requirements.txt` (a full pip
freeze, 200+ pins) lists `smi-python-commons==0.3.3` - older than the `0.4.0` `python-runner`
itself currently pins in its own `setup.py`. The frozen lockfile and the declared dependency graph
have already drifted apart. Exactly the kind of problem `setmy.info-js`'s Changesets-based
cascading version bump (§13.3, already implemented there, portable to this skeleton) exists to
prevent - a second, independent real-world case for it, after the `js-api-extend` chain on the JS
side.

**`behave` (Gherkin/BDD testing) is used as the test framework in all three repos** (`behave.ini`
+ `test/features/`), not `pytest`/`unittest` - a fundamentally different test paradigm (feature
files + step definitions) than anything `setmy.info-python`'s own `scripts/run_tests.py` handles.
Open question, not resolved here: does a BDD tier deserve its own phase/directory convention
(`test/bdd/`?), or does it fold into whichever of unit/integration/e2e a given `.feature` file's
scope matches? Needs a decision before any of these three actually move in.

**`bandit` is used for security static analysis**, distinct from `pip-audit` (dependency
vulnerabilities) - source-level pattern matching for unsafe code, the direct Python analogue of
the npm side's `eslint-plugin-security`. Worth knowing: `setmy.info-python`'s own `ruff` lint
config already `select`s the `S` rule family, which is Ruff's Rust reimplementation of Bandit's own
checks - the two tools check largely the same things. Migrating these repos in would either be
redundant with what `ruff check` already covers, or a chance to verify Ruff's `S` rules really do
cover what a real project relied on Bandit for - not verified either way here.

**`python-start-project` is a real deployable Flask app** (`gunicorn`+`gevent` in
`install_requires`, `application.yaml`/`application-dev.yaml` resource-profile-shaped config
files, `python_start_project/web_app/` with `templates/`+`static/`) - the Python equivalent of the
Angular-app migration opportunity already flagged on the JS side. Its `requirements.txt` is also
a genuine stress case for this skeleton's assumptions: 200+ pins including `tensorflow`, `torch`,
`jupyter`, `pandas`, `scikit-learn` - a full ML/notebook environment, not the lean zero-dependency
shape every `demo_module_*` here has. `bootstrap.py`'s topological editable-install approach
should still work unmodified (it doesn't care how heavy a module's *own* dependencies are), but
venv creation time and disk usage would look nothing like the current demo modules - worth
setting that expectation before anyone times a bootstrap run against it.

**No CI file in any of the three** (no `Jenkinsfile`, no GitHub Actions workflow) - the same gap
already found in every other sibling repo reviewed so far, JS and Python side alike.

## Round 2: conform bootstrap to the org's `requirements.txt` standard

Date: 2026-07-19

Told directly: this repo family's real standard is one `requirements.txt` per repo, installed via
`pip install -r requirements.txt` - confirmed against the very three sibling repos reviewed above
(`python-commons`/`python-runner`/`python-start-project` each keep exactly one `requirements.txt`
at the root). `requirements-dev.txt` (shared tooling only) plus a hand-rolled topological
`pip install -e` loop in `bootstrap.py` (item 4's earlier design) didn't match that.

34. **Renamed `requirements-dev.txt` → `requirements.txt`, added `-e ./packages/<name>` entries
    for all four workspace packages, and removed the manual topological install loop from
    `bootstrap.py`** - now a single `pip install -r requirements.txt` after venv creation.
    Verified, not assumed, that pip's resolver handles this correctly regardless of listing order:
    installed a deliberately *reverse*-ordered requirements file (`d`, `c`, `b`, `a` - the opposite
    of dependency order) into a scratch venv first, confirmed `demo_module_d`'s full dependency
    chain imported and ran correctly, before applying the same approach here. Re-ran the full clean
    -slate sequence (`rm -rf .venv`, `bootstrap.py`, `./ci-local/run.sh develop`) afterward - passes
    clean. `scripts/run_workspaces.py`'s phase fan-out still needs `workspace_utils.py`'s
    topological sort (build/test/publish/etc. order genuinely does matter there, unlike a single
    combined `pip install`), so that function wasn't removed, only bootstrap's own use of it.
    Trade-off worth recording: a new `packages/<name>` module now needs its `-e` line added to
    `requirements.txt` by hand - a real cost of one flat file over a workspace-aware tool, accepted
    because it matches how every other repo in this family already works.

## Round 3: Clean completeness / dirty-state safety, artifact selection, security gate policy

Date: 2026-08-25

Ports of `setmy.info-js/report.md` Round 10, items 45 and 46, to this repo. Item 44 there
(`build` deleting `dist/resources/`) does not apply: `scripts/build.py` never removes `dist/`.

35. **Clean did not clean everything, so a dirty tree could wedge the next run** (JS item 46).
    Per-module `clean.py` only ever removed the module's own `dist/`/`build/`/caches; nothing
    removed the root `.artifacts/`, `.deploy/`, `.signatures/`, `site/`, or a module's `site/`,
    and nothing stopped a test HTTP server left behind by a Ctrl-C between
    `pre-integration-test` and `post-integration-test` - its registration in
    `.artifacts/http-servers/<port>.json` then made the next `pre-integration-test` fail with
    "already registered" until deleted by hand. Maven's `clean` removes `target/`, and §2 row 2
    says Clean "MUST be safe to run from a dirty state". Fixed, all behind the one command
    everyone already runs (`run_workspaces.py clean` - README Lifecycle, `ci-local/lib.sh`
    `stage_preparation`, `Jenkinsfile` Preparation):
    - new `scripts/clean_root.py`, run by `run_workspaces.py` after the per-module fan-out (new
      `ROOT_FOLLOW_UP_SCRIPTS` table): SIGTERMs every pid registered under
      `.artifacts/http-servers/` (dead pid / unreadable file ignored, registration removed either
      way), *then* removes root `.artifacts/`, `.deploy/`, `.signatures/`, `site/`. Order matters -
      the registrations live inside `.artifacts/`.
    - `scripts/clean.py` `TARGET_DIRS` gains `site` (per-module report site).
    - `scripts/http_server.py start`: a state file whose pid no longer answers `os.kill(pid, 0)`
      is stale - removed and replaced, with a message. A live pid still fails, now naming the pid.
    - `scripts/package.py` empties its own `.artifacts/<dist>/` before `python -m build`, so a
      stale older-version wheel/sdist (or a previous `install-local` throwaway venv) can never
      accumulate next to the fresh one.
    - `scripts/install_local.py` and `scripts/publish.py` select the wheel/sdist whose filename
      matches the module's *current* `pyproject.toml` version via new
      `workspace_utils.find_dist_files()` (name normalized per PEP 427/625), instead of
      `sorted(glob)[-1]` (lexicographic - picks `1.9.0` over `1.10.0`) or "every dist file in the
      directory". `install_local.py` does the same for each transitive local dependency's wheel,
      using *that* module's declared version. No artifact for the current version is now a hard
      `sys.exit` with the name+version+directory in the message, in both scripts (install-local
      used to silently `return`).
    - Tooling tests added: `test_find_dist_files_selects_current_version_not_lexicographic_max`
      (unit; `1.9.0` vs `1.10.0` present, `1.10.0` chosen, sdist included, non-dist entries and
      unknown versions excluded), `test_start_replaces_stale_registration` and
      `test_start_still_fails_on_live_registration` (integration, real subprocesses).
36. **Security gate policy made explicit** (JS item 45). `pip-audit` has no severity-threshold
    flag, so unlike Maven `dependency-check`'s `failBuildOnCVSS` or the JS sibling's
    `npm audit --audit-level=high`, `security.py` gates on ANY finding. Recorded as deliberate
    policy in README (new "Security gate policy" section) and `security.py`'s docstring, with
    `--ignore-vuln <ID>` named as the per-finding escape hatch. Gate behaviour itself unchanged.
37. **`bootstrap.py` docstring claimed it recreates `.venv` from scratch every time**; the code
    reuses an existing one (`Reusing existing venv`). Docstring corrected to match the code
    (`rm -rf .venv` first for a genuinely from-scratch install).

Verified by running (fresh `python3 -m venv .venv` + `pip install -r requirements.txt`, Python
3.14.7): `run_workspaces.py clean` (root step prints the four removals), `resources --profile ci`,
`build`, `tooling_test.py` (12 passed, incl. the 3 new), `test`, `pre-integration-test` /
`integration-test` / `post-integration-test`, `package`, `install-local` (all four modules,
`c` and `d` resolving their local wheels), then `clean` again - `.artifacts/`, `.deploy/`,
`.signatures/`, `site/`, `packages/*/site/` all gone and no `http_server.py serve` process left.
Also by hand: planted a fake `setmy_info_demo_module_a-0.9.0-py3-none-any.whl` and re-ran
`package.py` for `a` - only `1.0.0` files remain; started a server, killed it, overwrote the state
file with pid 999999, `start` again succeeded ("Removing stale HTTP server registration"), a third
`start` against the now-live pid failed with "already registered (pid N is alive)", and
`run_workspaces.py clean` stopped that live server ("Stopped HTTP server pid N") and removed
`.artifacts/`. `ruff format --check .` and `ruff check .` both clean.

Not verified / found on the way, not fixed here:

- **`publish` dry-run (`twine check`) fails on the unmodified tree too**, independent of this
  round: hatchling is unpinned in every module's `[build-system] requires`, resolves to 1.32.0
  today, and writes `Metadata-Version: 2.5`, which `twine==6.2.0` rejects
  ("'2.5' is not a valid metadata version"). Reproduced with `git stash` on the pristine tree.
  Nothing in this round touches metadata; the version-matched `find_dist_files` selection itself
  works (twine was handed exactly the two `1.0.0` files). Fix options: bump `twine` in
  `requirements.txt` to a release that accepts 2.5, or pin `hatchling` in the four
  `pyproject.toml` files - a decision, not made here. Same open-item class as report item 1
  (unpinned/moving tool versions).
- **Root `site/index.html` is tracked in git despite `.gitignore`'s `site/`** (added before the
  ignore rule). Clean now removes root `site/` as specified, so after a clean `git status` shows
  `D site/index.html` until `aggregate_site.py` regenerates it; restored with `git checkout` after
  this verification. Recommended: `git rm --cached site/index.html` so generated output isn't
  tracked. Not done here (would be a commit-worthy change; nothing committed this round).
- `e2e`, `coverage`, `security`, `verify`, `sbom`, `sign`, `site`, `deploy` phases and the
  `ci-local/*.sh` cases were not re-run this round (untouched by these changes, except that
  `ci-local` runs would now stop at Publish on the twine issue above).

### Round 3 follow-ups (same day)

38. **`publish` dry-run fixed.** Root cause: `[build-system] requires = ["hatchling"]` was unpinned, so
    `python -m build` resolved hatchling 1.32.0, which writes `Metadata-Version: 2.5`; `twine==6.2.0` rejects that.
    Fixed both halves: `twine` bumped to `7.0.0` in `requirements.txt` (accepts 2.5), and hatchling pinned to
    `hatchling==1.32.0` in all four `packages/*/pyproject.toml` — Maven pins plugin versions for exactly this
    reason (a build backend that floats is a build that changes under you). Verified: `package` → `publish` dry-run
    `twine check` PASSED for all four modules, then a full `./ci-local/run.sh develop` EXIT 0 (the sentence above
    about `ci-local` stopping at Publish no longer applies).
39. **`site/index.html` untracked** (`git rm --cached site/index.html`; it was committed before `site/` entered
    `.gitignore`), so the root Clean no longer shows a spurious `D`. Shows as a staged deletion until committed.

### Hotfix branch support (same day)

See `setmy.info-js/report.md` Round 12 for the shared decision and change list. Here: `Jenkinsfile` 1.1.0 (Publish/Hotfix candidate stage, `HOTFIX_TO_*` flags, dead `MASTER_TO_PRELIVE` removed), `ci-local/hotfix-branch.sh` + `run.sh` dispatch, publish resolver accepts `hotfix*`, README. Verified: `./ci-local/run.sh hotfix-1.0.1` EXIT 0.


### `ci-local/` removed (same day)

The POSIX-`sh` CI emulation scripts were deleted; see `setmy.info-js/report.md` Round 13 for the decision. They were a
second hand-maintained copy of the `Jenkinsfile`'s stage order and branch gating (proven by the `hotfix*` addition
having to be written twice), and are to be replaced by a shared Groovy runner that reads the real `Jenkinsfile`.
`Jenkinsfile` is unchanged and remains the only CI definition. README, code comments and (JS side)
`requirements-rules.md` §3.11 re-synced; format/lint checks clean.
