from demo_module_b import create_descriptor_from_b, create_message_from_b, foo


def test_module_b_public_api_via_installed_package():
    assert create_message_from_b() == "message from module-b"
    assert foo() == "foo() from module-b"
    assert create_descriptor_from_b() == {"module": "b", "message": "message from module-b"}
