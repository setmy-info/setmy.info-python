from demo_module_a import create_descriptor_from_a, create_message_from_a, foo


def test_module_a_consumer_e2e():
    assert create_message_from_a() == "message from module-a"
    assert foo() == "foo() from module-a"
    assert create_descriptor_from_a() == {"module": "a", "message": "message from module-a"}
