from demo_module_b import create_descriptor_from_b, create_message_from_b, foo


def test_module_b_exposes_its_message():
    assert create_message_from_b() == "message from module-b"
    assert foo() == "foo() from module-b"
    assert create_descriptor_from_b() == {"module": "b", "message": "message from module-b"}
