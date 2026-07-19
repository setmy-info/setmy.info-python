from demo_module_c import create_descriptor_from_c, create_message_from_c, foo


def test_module_c_public_api_via_installed_package():
    message = create_message_from_c()
    assert "message from module-a" in message
    assert "message from module-b" in message
    assert foo() == "foo() from module-c"
    assert create_descriptor_from_c() == {"module": "c", "message": message}
