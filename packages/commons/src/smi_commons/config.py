"""Spring Boot style layered application configuration. Port of
``smi_python_commons.config.application`` (python-commons) and
``SetmyInfo.Commons.Config.Application`` (setmy.info-elixir), keeping their names,
their step order and their intermediate results.

Overload order - every layer overrides the one above it:

| Layer                                             | Selected by                   |
|---------------------------------------------------|-------------------------------|
| ``application.{json,yml,yaml}``                   | ``config_paths``, in order    |
| ``application-<profile>.{json,yml,yaml}``         | active profiles, in order     |
| optional files from ``SMI_OPTIONAL_CONFIG_FILES`` | environment                   |
| optional files from ``--smi-optional-config-files`` | CLI                         |
| ``${ENV_VAR}`` placeholders inside those files    | resolved as each file is read |
| environment variables (``SMI_...``)               | `smi_commons.overrides`       |
| CLI options (``--smi-...``)                       | `smi_commons.overrides`       |

Files merge deeply. ``local`` is the active profile unless ``SMI_PROFILES`` replaces the
list, or ``--smi-profiles`` replaces it again - the layers replace rather than
accumulate.

Usage::

    from smi_commons import Application

    application = Application(sys.argv[1:])
    port = application.get("smi.server.port", 8080)

    SMI_SERVER_PORT=9090 my-service --smi-profiles dev --smi-server-port 9091
"""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Iterable, Mapping, Sequence
from functools import reduce
from pathlib import Path
from typing import Any

import yaml

from smi_commons import overrides
from smi_commons.constants import (
    APPLICATION_FILE_PREFIX,
    APPLICATION_FILE_SUFFIXES,
    DEFAULT_CONFIG_PATHS,
    DEFAULT_OVERRIDE_ROOT_KEYS,
    DEFAULT_PROFILES,
    SMI_CONFIG_PATHS,
    SMI_CONFIG_PATHS_OPTION,
    SMI_NAME,
    SMI_NAME_OPTION,
    SMI_OPTIONAL_CONFIG_FILES,
    SMI_OPTIONAL_CONFIG_FILES_OPTION,
    SMI_PROFILES,
    SMI_PROFILES_OPTION,
)
from smi_commons.strings import resolve_placeholders, split_and_trim

YAML_SUFFIXES = (".yaml", ".yml")
JSON_SUFFIXES = (".json",)


def environment_list(environment: Mapping[str, str], name: str) -> list[str]:
    """A comma separated environment variable as a list; unset gives ``[]``."""
    return split_and_trim(environment.get(name))


def cli_list(argv: Sequence[str], name: str) -> list[str]:
    """A comma separated CLI option as a list; absent gives ``[]``."""
    return split_and_trim(overrides.find_option_value(argv, name))


def find_last_not_none_and_empty(*values: Sequence[str] | None) -> list[str]:
    """The last argument that is a non-empty list, or ``[]``."""
    result: list[str] = []
    for value in values:
        if value:
            result = list(value)
    return result


def merge_dicts(left: Any, right: Any) -> Any:
    """Deep merge, right side winning; a ``None`` on the right keeps the left value."""
    if isinstance(left, Mapping) and isinstance(right, Mapping):
        merged = dict(left)
        for key, value in right.items():
            merged[key] = merge_dicts(merged.get(key), value) if key in merged else value
        return merged
    if right is None:
        return left
    return right


def merge_config(contents: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Folds parsed files into one configuration, in load order."""
    return reduce(merge_dicts, contents, {})


def application_files(profiles: Sequence[str]) -> list[str]:
    """``application.json``, ``.yml``, ``.yaml``, then the same per profile, in order."""
    prefixes = [APPLICATION_FILE_PREFIX] + [
        f"{APPLICATION_FILE_PREFIX}-{profile}" for profile in profiles
    ]
    return [f"{prefix}.{suffix}" for prefix in prefixes for suffix in APPLICATION_FILE_SUFFIXES]


def parse_file(path: Path, environment: Mapping[str, str]) -> dict[str, Any]:
    """Reads a YAML or JSON file, ``${ENV_VAR}`` placeholders resolved before parsing. A
    file with an unknown suffix or without a mapping at its root contributes nothing."""
    text = resolve_placeholders(path.read_text(encoding="utf-8"), environment)
    suffix = path.suffix.lower()
    if suffix in YAML_SUFFIXES:
        parsed = yaml.safe_load(text)
    elif suffix in JSON_SUFFIXES:
        parsed = json.loads(text)
    else:
        parsed = None
    return dict(parsed) if isinstance(parsed, Mapping) else {}


class Application:
    """The loaded configuration and every intermediate step that produced it."""

    def __init__(
        self,
        argv: Sequence[str] | None = None,
        *,
        config_paths: Sequence[str | Path] | None = None,
        default_profiles: Sequence[str] | None = None,
        override_root_keys: Sequence[str] | None = DEFAULT_OVERRIDE_ROOT_KEYS,
        environment: Mapping[str, str] | None = None,
    ) -> None:
        """``argv`` defaults to ``sys.argv[1:]`` and ``environment`` to ``os.environ``;
        ``config_paths``, ``default_profiles`` and ``override_root_keys`` replace the
        `smi_commons.constants` defaults."""
        self.argv: list[str] = list(sys.argv[1:] if argv is None else argv)
        self.environment: dict[str, str] = dict(os.environ if environment is None else environment)
        self.override_root_keys = override_root_keys

        self.env_config_paths = environment_list(self.environment, SMI_CONFIG_PATHS)
        self.cli_config_paths = cli_list(self.argv, SMI_CONFIG_PATHS_OPTION)
        self.config_paths: list[str] = [
            *(
                str(path)
                for path in (DEFAULT_CONFIG_PATHS if config_paths is None else config_paths)
            ),
            *self.env_config_paths,
            *self.cli_config_paths,
        ]

        self.env_profiles = environment_list(self.environment, SMI_PROFILES)
        self.cli_profiles = cli_list(self.argv, SMI_PROFILES_OPTION)
        self.profiles: list[str] = find_last_not_none_and_empty(
            DEFAULT_PROFILES if default_profiles is None else default_profiles,
            self.env_profiles,
            self.cli_profiles,
        )

        self.application_files = application_files(self.profiles)
        self.optional_files: list[str] = [
            *environment_list(self.environment, SMI_OPTIONAL_CONFIG_FILES),
            *cli_list(self.argv, SMI_OPTIONAL_CONFIG_FILES_OPTION),
        ]
        self.loaded_files: list[tuple[Path, dict[str, Any]]] = [
            (path, parse_file(path, self.environment)) for path in self._existing_files()
        ]
        self.file_configuration = merge_config(parsed for _, parsed in self.loaded_files)

        self.environment_overrides = overrides.environment_overrides(
            self.file_configuration, self.environment, override_root_keys
        )
        with_environment = overrides.apply_overrides(
            self.file_configuration, self.environment_overrides
        )
        self.cli_overrides = overrides.cli_overrides(
            with_environment, self.argv, override_root_keys
        )
        self.configuration: dict[str, Any] = overrides.apply_overrides(
            with_environment, self.cli_overrides
        )

        self.name: str = (
            overrides.find_option_value(self.argv, SMI_NAME_OPTION)
            or self.environment.get(SMI_NAME)
            or overrides.get_in(self.configuration, ("application", "name"))
            or "default"
        )

    def _existing_files(self) -> list[Path]:
        candidates = [
            Path(directory) / file_name
            for directory in self.config_paths
            for file_name in self.application_files
        ] + [Path(file_name) for file_name in self.optional_files]
        return [path for path in candidates if path.is_file()]

    def get(self, path: str | Iterable[str], default: Any = None) -> Any:
        """A value by dotted path (``"smi.server.port"``) or key sequence; ``default`` when
        absent or ``None``."""
        keys = path.split(".") if isinstance(path, str) else list(path)
        value = overrides.get_in(self.configuration, keys)
        return default if value is None else value

    def as_dict(self) -> dict[str, Any]:
        """A JSON-friendly summary: name, profiles, paths, loaded files, configuration."""
        return {
            "name": self.name,
            "profiles": self.profiles,
            "configPaths": self.config_paths,
            "loadedFiles": [str(path) for path, _ in self.loaded_files],
            "environmentOverrides": {
                ".".join(path): v for path, v in self.environment_overrides.items()
            },
            "cliOverrides": {".".join(path): v for path, v in self.cli_overrides.items()},
            "configuration": self.configuration,
        }
