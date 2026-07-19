"""Module A - base module, no local dependencies."""


def create_message_from_a():
    return "message from module-a"


def foo():
    message = "foo() from module-a"
    print(message)
    return message


def create_descriptor_from_a():
    return {"module": "a", "message": create_message_from_a()}
