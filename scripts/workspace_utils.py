"""Shared workspace discovery/topological-sort helpers.

Mirrors ``setmy.info-js``'s ``tools/workspace-utils.js`` one-to-one: no
native Python workspace manifest exists (this repo uses plain ``venv`` +
``pip install -e``, per project decision), so this module is the thing
that actually knows what "the workspace" is - every other ``scripts/*.py``
imports it rather than re-deriving package discovery/ordering itself.

Not runnable directly - imported by the other scripts.
"""

from __future__ import annotations

import json
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PACKAGES_DIR = ROOT_DIR / "packages"
VENV_DIR = ROOT_DIR / ".venv"


def venv_bin(name: str) -> Path:
    """Path to an executable inside the project-local .venv - explicit,
    not relying on the caller having `source .venv/bin/activate`d, since
    CI invocations can't assume an activated shell. Mirrors the
    JS side's resolveLocalBin()/npmCommand platform-suffix handling."""
    import sys

    if sys.platform == "win32":
        return VENV_DIR / "Scripts" / f"{name}.exe"

    return VENV_DIR / "bin" / name


@dataclass
class Workspace:
    path: Path
    dist_name: str  # PyPI distribution name, e.g. "setmy-info-demo-module-a"
    import_name: str  # importable package name, e.g. "demo_module_a"
    version: str
    pyproject: dict
    local_dependencies: list[str] = field(default_factory=list)

    @property
    def src_dir(self) -> Path:
        return self.path / "src" / self.import_name

    @property
    def dist_dir(self) -> Path:
        return self.path / "dist"

    @property
    def is_typed(self) -> bool:
        """Mirrors resolveSrcEntry's src/index.ts opt-in check on the JS
        side: a module opts into the typed (mypy-checked) mode purely by
        having its own [tool.mypy] table, no other change required."""
        return "mypy" in self.pyproject.get("tool", {})


def read_pyproject(path: Path) -> dict:
    with (path / "pyproject.toml").open("rb") as handle:
        return tomllib.load(handle)


def _import_name_from_dist_name(dist_name: str) -> str:
    # setmy-info-demo-module-a -> demo_module_a (drop the org prefix,
    # normalize hyphens to underscores, same normalization pip itself
    # applies to distribution names per PEP 503/PEP 625).
    normalized = re.sub(r"^setmy[-_]info[-_]", "", dist_name)
    return normalized.replace("-", "_")


def get_workspace_info(path: Path) -> Workspace:
    pyproject = read_pyproject(path)
    project = pyproject["project"]
    dist_name = project["name"]
    import_name = _import_name_from_dist_name(dist_name)

    return Workspace(
        path=path,
        dist_name=dist_name,
        import_name=import_name,
        version=project["version"],
        pyproject=pyproject,
    )


def get_workspaces() -> list[Workspace]:
    if not PACKAGES_DIR.exists():
        return []

    infos = [
        get_workspace_info(entry)
        for entry in sorted(PACKAGES_DIR.iterdir())
        if entry.is_dir() and (entry / "pyproject.toml").exists()
    ]

    # A dependency is "local" iff it names another workspace's dist name -
    # detected against the actual discovered workspace names, not a
    # hard-coded prefix list, same reasoning as the JS side.
    workspace_names = {info.dist_name for info in infos}

    for info in infos:
        declared = info.pyproject["project"].get("dependencies", [])
        # Dependency specifiers may carry version constraints
        # ("setmy-info-demo-module-a==1.0.0" or "...>=1.0"); only the bare
        # name matters for local-workspace detection.
        names = {re.split(r"[<>=!~\s\[]", dep, maxsplit=1)[0] for dep in declared}
        info.local_dependencies = sorted(names & workspace_names)

    return infos


def sort_workspaces_topologically(workspaces: list[Workspace]) -> list[Workspace]:
    pending = {workspace.dist_name: workspace for workspace in workspaces}
    sorted_workspaces: list[Workspace] = []

    while pending:
        ready = sorted(
            (
                workspace
                for workspace in pending.values()
                if all(dep not in pending for dep in workspace.local_dependencies)
            ),
            key=lambda workspace: workspace.dist_name,
        )

        if not ready:
            raise RuntimeError("Circular workspace dependency detected.")

        for workspace in ready:
            sorted_workspaces.append(workspace)
            del pending[workspace.dist_name]

    return sorted_workspaces


def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def remove_directory(path: Path) -> None:
    import shutil

    shutil.rmtree(path, ignore_errors=True)


def normalized_dist_filename_prefix(dist_name: str) -> str:
    """The distribution-name component of a wheel/sdist filename, as the
    build backend writes it (PEP 427 / PEP 625): runs of ``-``, ``_``,
    ``.`` collapse to a single ``_``, lower-cased."""
    return re.sub(r"[-_.]+", "_", dist_name).lower()


def find_dist_files(artifacts_dir: Path, dist_name: str, version: str) -> list[Path]:
    """Every wheel and sdist in ``artifacts_dir`` built from exactly this
    ``dist_name``@``version`` - wheels first, then sdists.

    Selecting by the module's *current* declared version, not by
    ``sorted(glob)[-1]``: a lexicographic sort picks ``1.9.0`` over
    ``1.10.0``, and an un-narrowed glob ships every stale older-version
    artifact that ever accumulated in the directory. Returns an empty
    list when nothing matches (caller decides whether that is fatal).
    """
    if not artifacts_dir.is_dir():
        return []

    prefix = normalized_dist_filename_prefix(dist_name)
    wheels = sorted(artifacts_dir.glob(f"{prefix}-{version}-*.whl"))
    sdists = sorted(artifacts_dir.glob(f"{prefix}-{version}.tar.gz"))
    return wheels + sdists
