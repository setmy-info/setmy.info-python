"""Module C - depends on modules a and b.

Configuration comes from the bundled ``resources/application*.yaml`` through
`smi_commons` - profile, environment and CLI overrides included; see `config`."""

from __future__ import annotations

import logging
from pathlib import Path

from demo_module_a import create_message_from_a
from demo_module_b import create_message_from_b
from smi_commons import Application

RESOURCES_DIR = Path(__file__).parent / "resources"

logger = logging.getLogger(__name__)


def create_message_from_c() -> str:
    """The greeting message published by module c."""
    return f"message from module-c ({create_message_from_a()}, {create_message_from_b()})"


def foo() -> str:
    """Logs and returns module c's foo message."""
    message = "foo() from module-c"
    logger.info(message)
    return message


def create_descriptor_from_c() -> dict[str, str]:
    """A descriptor identifying module c and its message."""
    return {"module": "c", "message": create_message_from_c()}


def config(argv: list[str] | None = None) -> Application:
    """The module's configuration: bundled ``resources/`` first, then the ``SMI_*``
    environment and the ``--smi-*`` options in ``argv`` (none by default)."""
    return Application([] if argv is None else argv, config_paths=[RESOURCES_DIR])
