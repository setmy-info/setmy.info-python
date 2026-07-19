"""Module C - depends on a (untyped) and b (typed): §9.4's coexistence
proof. c itself stays plain/untyped, and neither imports below need to
know or care that demo_module_b was written with static types (§9.3)."""

from demo_module_a import create_message_from_a
from demo_module_b import create_message_from_b


def create_message_from_c():
    return f"message from module-c ({create_message_from_a()}, {create_message_from_b()})"


def foo():
    message = "foo() from module-c"
    print(message)
    return message


def create_descriptor_from_c():
    return {"module": "c", "message": create_message_from_c()}
