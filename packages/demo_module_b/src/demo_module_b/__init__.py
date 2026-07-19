"""Module B - the typed worked example (§9): full type hints, checked by
mypy --strict during Validate (§2 row 3) because this module has its own
[tool.mypy] table in pyproject.toml. Downstream modules (c, d - plain,
untyped) consume it exactly like any other module (§9.3): they never
need to know or care it was written with static types."""

from __future__ import annotations

from typing import TypedDict


class DescriptorB(TypedDict):
    module: str
    message: str


def create_message_from_b() -> str:
    return "message from module-b"


def foo() -> str:
    message: str = "foo() from module-b"
    print(message)
    return message


def create_descriptor_from_b() -> DescriptorB:
    return {"module": "b", "message": create_message_from_b()}
