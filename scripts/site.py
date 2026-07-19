#!/usr/bin/env python
"""Site phase (§2 row 22, "report"; §8 in full) for a single workspace.
Generates and links: API docs (docs.py), a lint report, a coverage
report, and (root-level, shared - see security.py/sbom.py) links to the
security report and SBOM. Folded into one file rather than the JS
side's five separate report-generator scripts - fewer moving parts for
a from-scratch build, same §8.1 categories covered; not enumerated as a
gap, just a different file-count choice."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from site_utils import escape_html, write_page
from workspace_utils import ROOT_DIR, get_workspace_info, venv_bin


def generate_docs(workspace) -> Path | None:
    python = str(venv_bin("python"))
    subprocess.run(
        [python, str(Path(__file__).parent / "docs.py")], cwd=workspace.path, check=False
    )
    docs_index = workspace.path / "site" / "docs" / "index.html"
    return docs_index if docs_index.exists() else None


def generate_lint_report(workspace) -> Path:
    out_dir = workspace.path / "site" / "lint"
    out_dir.mkdir(parents=True, exist_ok=True)

    ruff = str(venv_bin("ruff"))
    result = subprocess.run(
        [ruff, "check", str(workspace.src_dir), "--output-format=json"],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
    )

    try:
        findings = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        findings = []

    (out_dir / "ruff.json").write_text(json.dumps(findings, indent=2) + "\n", encoding="utf-8")

    if findings:
        rows = "\n".join(
            f"<tr><td>{escape_html(f['filename'])}</td>"
            f"<td>{f['location']['row']}:{f['location']['column']}</td>"
            f"<td>{escape_html(f['code'])}</td>"
            f"<td>{escape_html(f['message'])}</td></tr>"
            for f in findings
        )
        body = (
            f"<p>{len(findings)} finding(s)</p>"
            f"<table><thead><tr><th>File</th><th>Position</th><th>Rule</th><th>Message</th></tr>"
            f"</thead><tbody>{rows}</tbody></table>"
        )
    else:
        body = '<p class="ok">No lint findings.</p>'

    write_page(out_dir / "index.html", f"Lint report - {workspace.dist_name}", body)
    return out_dir / "index.html"


def generate_coverage_report(workspace) -> Path | None:
    unit_dir = workspace.path / "test" / "unit"
    if not unit_dir.exists() or not any(unit_dir.glob("test_*.py")):
        return None

    coverage_bin = str(venv_bin("coverage"))
    data_file = workspace.path / ".coverage"
    out_dir = workspace.path / "site" / "coverage"

    subprocess.run(
        [
            coverage_bin,
            "run",
            f"--data-file={data_file}",
            f"--source={workspace.import_name}",
            "-m",
            "pytest",
            str(unit_dir),
        ],
        cwd=workspace.path,
        check=False,
    )
    subprocess.run(
        [coverage_bin, "html", f"--data-file={data_file}", "-d", str(out_dir)],
        cwd=workspace.path,
        check=False,
    )

    index = out_dir / "index.html"
    return index if index.exists() else None


def generate_dependency_tree() -> Path:
    """Root-level, shared - same reasoning as security.py/sbom.py: one
    resolved environment, so pipdeptree only needs to run once and every
    module's site.py can link to the same output."""
    out_path = ROOT_DIR / ".artifacts" / "dependency-tree.json"

    if not out_path.exists():
        out_path.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(
            [str(venv_bin("pipdeptree")), "--json-tree"],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
        )
        out_path.write_text(result.stdout or "[]", encoding="utf-8")

    return out_path


def main() -> None:
    workspace = get_workspace_info(Path.cwd())
    site_dir = workspace.path / "site"

    print(f"Generating site for {workspace.dist_name}")

    links = []

    docs_index = generate_docs(workspace)
    if docs_index:
        links.append('<li><a href="./docs/index.html">API docs (pdoc)</a></li>')

    generate_lint_report(workspace)
    links.append('<li><a href="./lint/index.html">Lint report (ruff)</a></li>')

    coverage_index = generate_coverage_report(workspace)
    if coverage_index:
        links.append('<li><a href="./coverage/index.html">Coverage report</a></li>')

    security_report = ROOT_DIR / ".artifacts" / "security-report.json"
    if security_report.exists():
        links.append(
            f'<li><a href="{security_report.relative_to(site_dir, walk_up=True)}">'
            "Security report (pip-audit, shared across all modules)</a></li>"
        )

    sbom_path = ROOT_DIR / ".artifacts" / "sbom.json"
    if sbom_path.exists():
        links.append(
            f'<li><a href="{sbom_path.relative_to(site_dir, walk_up=True)}">'
            "SBOM (shared across all modules)</a></li>"
        )

    dependency_tree_path = generate_dependency_tree()
    links.append(
        f'<li><a href="{dependency_tree_path.relative_to(site_dir, walk_up=True)}">'
        "Dependency tree (pipdeptree, shared across all modules)</a></li>"
    )

    write_page(
        site_dir / "index.html",
        f"{workspace.dist_name} - project site",
        f"<p>Version {workspace.version}</p><ul>{''.join(links)}</ul>",
    )

    print(f"Created {site_dir / 'index.html'}")


if __name__ == "__main__":
    main()
