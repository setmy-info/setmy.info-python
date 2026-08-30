"""Module B - base module of the dependency demo, no local dependencies.

Configuration comes from the bundled ``resources/application*.yaml`` through
`smi_commons` - profile, environment and CLI overrides included; see `config`."""

from __future__ import annotations

import logging
from pathlib import Path

from smi_commons import Application

RESOURCES_DIR = Path(__file__).parent / "resources"

logger = logging.getLogger(__name__)


def create_message_from_b() -> str:
    """The greeting message published by module b."""
    return "message from module-b"


def foo() -> str:
    """Logs and returns module b's foo message."""
    message = "foo() from module-b"
    logger.info(message)
    return message


def create_descriptor_from_b() -> dict[str, str]:
    """A descriptor identifying module b and its message."""
    return {"module": "b", "message": create_message_from_b()}


def config(argv: list[str] | None = None) -> Application:
    """The module's configuration: bundled ``resources/`` first, then the ``SMI_*``
    environment and the ``--smi-*`` options in ``argv`` (none by default)."""
    return Application([] if argv is None else argv, config_paths=[RESOURCES_DIR])
