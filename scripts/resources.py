#!/usr/bin/env python
"""Resources phase (§2 row 6, "gate"; §6 in full). Text-level,
format-agnostic ``${propertyName}`` substitution from the active
profile - works unchanged on JSON, YAML, XML, .env, or plain text, the
same way Maven resource filtering does. Direct mirror of
``tools/resources.js``, including the "no resources/ dir = silent no-op"
rule (§6.5) and the "unresolved token stays literal + warns" rule (§6.4).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from profile_utils import resolve_profile_arg, resolve_profile_properties
from workspace_utils import get_workspace_info

TOKEN_PATTERN = re.compile(r"\$\{([^}]+)\}")


def filter_content(
    content: str, file_name: str, properties: dict, dist_name: str, profile: str
) -> str:
    def replace(match: re.Match) -> str:
        key = match.group(1)
        if key not in properties:
            print(
                f"Warning: {dist_name}/resources/{file_name} references unresolved "
                f'property "${{{key}}}" for profile "{profile}"',
                file=sys.stderr,
            )
            return match.group(0)
        return str(properties[key])

    return TOKEN_PATTERN.sub(replace, content)


def copy_and_filter_directory(
    source_dir: Path, target_dir: Path, properties: dict, dist_name: str, profile: str
) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)

    for entry in source_dir.iterdir():
        target_path = target_dir / entry.name

        if entry.is_dir():
            copy_and_filter_directory(entry, target_path, properties, dist_name, profile)
            continue

        content = entry.read_text(encoding="utf-8")
        target_path.write_text(
            filter_content(content, entry.name, properties, dist_name, profile),
            encoding="utf-8",
        )


def main() -> None:
    workspace = get_workspace_info(Path.cwd())
    resources_dir = workspace.path / "resources"
    out_dir = workspace.path / "dist" / "resources"

    if not resources_dir.exists():
        print(f"No resources directory for {workspace.dist_name}, skipping")
        return

    try:
        profile = resolve_profile_arg(sys.argv[1:])
    except ValueError as error:
        sys.exit(str(error))

    properties = resolve_profile_properties(profile, workspace.path)

    import shutil

    shutil.rmtree(out_dir, ignore_errors=True)
    copy_and_filter_directory(resources_dir, out_dir, properties, workspace.dist_name, profile)

    print(f'Filtered resources for {workspace.dist_name} with profile "{profile}" into {out_dir}')


if __name__ == "__main__":
    main()
