"""Module D - depends on module c, the deepest node of the demo graph.

Configuration comes from the bundled ``resources/application*.yaml`` through
`smi_commons` - profile, environment and CLI overrides included; see `config`."""

from __future__ import annotations

import logging
from pathlib import Path

from demo_module_c import create_message_from_c
from smi_commons import Application

RESOURCES_DIR = Path(__file__).parent / "resources"

logger = logging.getLogger(__name__)


def create_message_from_d() -> str:
    """The greeting message published by module d."""
    return f"message from module-d ({create_message_from_c()})"


def foo() -> str:
    """Logs and returns module d's foo message."""
    message = "foo() from module-d"
    logger.info(message)
    return message


def create_descriptor_from_d() -> dict[str, str]:
    """A descriptor identifying module d and its message."""
    return {"module": "d", "message": create_message_from_d()}


def config(argv: list[str] | None = None) -> Application:
    """The module's configuration: bundled ``resources/`` first, then the ``SMI_*``
    environment and the ``--smi-*`` options in ``argv`` (none by default)."""
    return Application([] if argv is None else argv, config_paths=[RESOURCES_DIR])
