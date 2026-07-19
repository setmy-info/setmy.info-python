"""Module D - depends on c (which depends on a and b), the deepest node
in the demo dependency graph: a,b -> c -> d."""

from demo_module_c import create_message_from_c


def create_message_from_d():
    return f"message from module-d ({create_message_from_c()})"


def foo():
    message = "foo() from module-d"
    print(message)
    return message


def create_descriptor_from_d():
    return {"module": "d", "message": create_message_from_d()}
