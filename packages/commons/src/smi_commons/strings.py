"""String helpers - ``smi_python_commons.string.operations``' subset this library needs."""

from __future__ import annotations

import re
from collections.abc import Mapping

PLACEHOLDER_PATTERN = re.compile(r"\$\{([^}]+)\}")

TRUE_WORDS = frozenset({"true", "yes", "on", "1"})
FALSE_WORDS = frozenset({"false", "no", "off", "0"})


def split_and_trim(value: str | None, separator: str = ",") -> list[str]:
    """``"a, b ,,c"`` -> ``["a", "b", "c"]``; ``None`` and blanks give ``[]``."""
    if not value:
        return []
    return [item.strip() for item in value.split(separator) if item.strip()]


def to_boolean(value: str, default: bool) -> bool:
    """``true/yes/on/1`` and ``false/no/off/0``, case-insensitive; anything else is ``default``."""
    lowered = value.strip().lower()
    if lowered in TRUE_WORDS:
        return True
    if lowered in FALSE_WORDS:
        return False
    return default


def to_int(value: str, default: int) -> int:
    try:
        return int(value.strip())
    except ValueError:
        return default


def to_float(value: str, default: float) -> float:
    try:
        return float(value.strip())
    except ValueError:
        return default


def find_named_placeholders(text: str) -> list[str]:
    """The distinct ``NAME``s of every ``${NAME}`` in ``text``, in order of appearance."""
    return list(dict.fromkeys(PLACEHOLDER_PATTERN.findall(text)))


def replace_named_placeholder(text: str, name: str, value: str) -> str:
    return text.replace("${" + name + "}", value)


def resolve_placeholders(text: str, variables: Mapping[str, str]) -> str:
    """Replaces every ``${NAME}`` whose variable is set. An unset one stays literal, so the
    miss is visible in the parsed configuration instead of becoming an empty string."""
    for name in find_named_placeholders(text):
        value = variables.get(name)
        if value is not None:
            text = replace_named_placeholder(text, name, value)
    return text
