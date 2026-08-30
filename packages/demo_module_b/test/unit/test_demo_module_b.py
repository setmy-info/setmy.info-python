"""Unit tier: fast, in-process, no files, no environment, no network."""

import unittest

from demo_module_b import create_descriptor_from_b, create_message_from_b, foo


class DemoModuleBTest(unittest.TestCase):
    def test_message(self):
        self.assertEqual(create_message_from_b(), "message from module-b")

    def test_foo(self):
        self.assertEqual(foo(), "foo() from module-b")

    def test_descriptor(self):
        self.assertEqual(
            create_descriptor_from_b(), {"module": "b", "message": create_message_from_b()}
        )


if __name__ == "__main__":
    unittest.main()
