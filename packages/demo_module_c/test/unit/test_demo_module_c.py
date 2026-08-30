"""Unit tier: fast, in-process, no files, no environment, no network."""

import unittest

from demo_module_c import create_descriptor_from_c, create_message_from_c, foo


class DemoModuleCTest(unittest.TestCase):
    def test_message(self):
        self.assertEqual(
            create_message_from_c(),
            "message from module-c (message from module-a, message from module-b)",
        )

    def test_foo(self):
        self.assertEqual(foo(), "foo() from module-c")

    def test_descriptor(self):
        self.assertEqual(
            create_descriptor_from_c(), {"module": "c", "message": create_message_from_c()}
        )


if __name__ == "__main__":
    unittest.main()
