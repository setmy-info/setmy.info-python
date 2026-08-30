"""The two override layers *above* the configuration files: environment variables, then
CLI options. Port of ``SetmyInfo.Commons.Config.Overrides``.

Only *existing leaf paths* under an allowed root key can be overridden, so an override
can change a configured value but never invent one. A key absent from every loaded file
is not overridable - declare it in ``application.yaml`` with a default and override that.
That rule is also what makes the mapping unambiguous: ``SMI_A_B_C`` binds to whichever
of ``smi.a.b.c`` / ``smi.a.bC`` / ``smi.aB.c`` actually exists.

Each path yields two candidate names, tried in order, so both the underscore-per-word
form and Spring Boot's run-the-words-together form work::

    ["smi", "server", "port"]  -> SMI_SERVER_PORT    --smi-server-port
    ["smi", "apiBaseUrl"]      -> SMI_API_BASE_URL   --smi-api-base-url
                                  SMI_APIBASEURL     --smi-apibaseurl

The override string is coerced to the type of the value it replaces: a YAML ``port: 8080``
stays an ``int``, ``secure: false`` stays a ``bool``, a list splits on commas, anything
else stays a ``str``.
"""

from __future__ import annotations

import copy
import re
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any

from smi_commons.constants import DEFAULT_OVERRIDE_ROOT_KEYS, RESERVED_ENVIRONMENT_VARIABLES
from smi_commons.strings import split_and_trim, to_boolean, to_float, to_int

ConfigPath = tuple[str, ...]
Overrides = dict[ConfigPath, Any]

_CAMEL_BOUNDARY = re.compile(r"([a-z0-9])([A-Z])")
_NON_ALNUM = re.compile(r"[^A-Za-z0-9]+")


def leaf_paths(config: Mapping[str, Any], root_keys: Sequence[str] | None) -> list[ConfigPath]:
    """Every path to a non-mapping leaf, restricted to ``root_keys`` (``None`` = all)."""
    paths: list[ConfigPath] = []
    for key, value in config.items():
        if root_keys is not None and str(key) not in root_keys:
            continue
        paths.extend(_paths_of(str(key), value))
    return paths


def _paths_of(key: str, value: Any) -> list[ConfigPath]:
    if isinstance(value, Mapping) and value:
        return [
            (key, *child)
            for child_key, child_value in value.items()
            for child in _paths_of(str(child_key), child_value)
        ]
    return [(key,)]


def _snake_segment(segment: str) -> str:
    return _flat_segment(_CAMEL_BOUNDARY.sub(r"\1_\2", segment))


def _flat_segment(segment: str) -> str:
    return _NON_ALNUM.sub("_", segment)


def _name_variants(path: ConfigPath, joiner: str) -> list[str]:
    variants = [
        "_".join(segment_function(segment) for segment in path).replace("_", joiner)
        for segment_function in (_snake_segment, _flat_segment)
    ]
    return list(dict.fromkeys(variants))


def environment_variable_names(path: ConfigPath) -> list[str]:
    """Candidate environment variable names for a config path, most specific first."""
    return list(dict.fromkeys(name.upper() for name in _name_variants(path, "_")))


def cli_option_names(path: ConfigPath) -> list[str]:
    """Candidate CLI long options for a config path, most specific first."""
    return list(dict.fromkeys("--" + name.lower() for name in _name_variants(path, "-")))


def all_cli_option_names(
    config: Mapping[str, Any], root_keys: Sequence[str] | None = DEFAULT_OVERRIDE_ROOT_KEYS
) -> list[str]:
    """Every CLI option that could override something in ``config``."""
    names = [name for path in leaf_paths(config, root_keys) for name in cli_option_names(path)]
    return list(dict.fromkeys(names))


def get_in(config: Mapping[str, Any], path: Iterable[str], default: Any = None) -> Any:
    current: Any = config
    for key in path:
        if not isinstance(current, Mapping) or key not in current:
            return default
        current = current[key]
    return current


def find_option_value(argv: Sequence[str], name: str) -> str | None:
    """The value of ``name`` in ``argv`` - ``--name value`` or ``--name=value``; the last
    occurrence wins, so a later option overrides an earlier one."""
    value = None
    for index, argument in enumerate(argv):
        if argument == name and index + 1 < len(argv):
            value = argv[index + 1]
        elif argument.startswith(name + "="):
            value = argument[len(name) + 1 :]
    return value


def coerce_like(current: Any, raw: str) -> Any:
    """``raw`` converted to the type of ``current`` (``bool`` before ``int``: it is a subclass)."""
    if isinstance(current, bool):
        return to_boolean(raw, current)
    if isinstance(current, int):
        return to_int(raw, current)
    if isinstance(current, float):
        return to_float(raw, current)
    if isinstance(current, list):
        return split_and_trim(raw)
    return raw


def collect(
    config: Mapping[str, Any],
    root_keys: Sequence[str] | None,
    names_builder: Callable[[ConfigPath], Iterable[str]],
    lookup: Callable[[str], str | None],
) -> Overrides:
    """``{path: coerced_value}`` for every leaf whose first present candidate name
    ``lookup`` resolves. The seam unit tests use instead of the real environment."""
    overrides: Overrides = {}
    for path in leaf_paths(config, root_keys):
        for name in names_builder(path):
            raw = lookup(name)
            if raw is not None:
                overrides[path] = coerce_like(get_in(config, path), raw)
                break
    return overrides


def environment_overrides(
    config: Mapping[str, Any],
    environment: Mapping[str, str],
    root_keys: Sequence[str] | None = DEFAULT_OVERRIDE_ROOT_KEYS,
) -> Overrides:
    """Overrides from ``environment``; the ``SMI_*`` control variables are never consumed."""

    def names(path: ConfigPath) -> list[str]:
        return [
            name
            for name in environment_variable_names(path)
            if name not in RESERVED_ENVIRONMENT_VARIABLES
        ]

    return collect(config, root_keys, names, environment.get)


def cli_overrides(
    config: Mapping[str, Any],
    argv: Sequence[str],
    root_keys: Sequence[str] | None = DEFAULT_OVERRIDE_ROOT_KEYS,
) -> Overrides:
    """Overrides from ``argv``."""
    return collect(config, root_keys, cli_option_names, lambda name: find_option_value(argv, name))


def apply_overrides(config: Mapping[str, Any], overrides: Overrides) -> dict[str, Any]:
    """A deep copy of ``config`` with ``overrides`` written in."""
    result: dict[str, Any] = copy.deepcopy(dict(config))
    for path, value in overrides.items():
        target = result
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
    return result
