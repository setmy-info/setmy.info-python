from demo_module_d import create_descriptor_from_d, create_message_from_d, foo


def test_module_d_wraps_c():
    message = create_message_from_d()
    assert "message from module-a" in message
    assert "message from module-b" in message
    assert "message from module-c" in message
    assert foo() == "foo() from module-d"
    assert create_descriptor_from_d() == {"module": "d", "message": message}
