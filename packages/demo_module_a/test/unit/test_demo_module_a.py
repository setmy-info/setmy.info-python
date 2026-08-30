"""Unit tier: fast, in-process, no files, no environment, no network."""

import unittest

from demo_module_a import create_descriptor_from_a, create_message_from_a, foo


class DemoModuleATest(unittest.TestCase):
    def test_message(self):
        self.assertEqual(create_message_from_a(), "message from module-a")

    def test_foo(self):
        self.assertEqual(foo(), "foo() from module-a")

    def test_descriptor(self):
        self.assertEqual(
            create_descriptor_from_a(), {"module": "a", "message": create_message_from_a()}
        )


if __name__ == "__main__":
    unittest.main()
