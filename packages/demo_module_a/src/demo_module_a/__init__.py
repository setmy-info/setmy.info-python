"""Module A - base module of the dependency demo, no local dependencies.

Configuration comes from the bundled ``resources/application*.yaml`` through
`smi_commons` - profile, environment and CLI overrides included; see `config`."""

from __future__ import annotations

import logging
from pathlib import Path

from smi_commons import Application

RESOURCES_DIR = Path(__file__).parent / "resources"

logger = logging.getLogger(__name__)


def create_message_from_a() -> str:
    """The greeting message published by module a."""
    return "message from module-a"


def foo() -> str:
    """Logs and returns module a's foo message."""
    message = "foo() from module-a"
    logger.info(message)
    return message


def create_descriptor_from_a() -> dict[str, str]:
    """A descriptor identifying module a and its message."""
    return {"module": "a", "message": create_message_from_a()}


def config(argv: list[str] | None = None) -> Application:
    """The module's configuration: bundled ``resources/`` first, then the ``SMI_*``
    environment and the ``--smi-*`` options in ``argv`` (none by default)."""
    return Application([] if argv is None else argv, config_paths=[RESOURCES_DIR])
