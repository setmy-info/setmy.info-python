"""Unit tier: fast, in-process, no files, no environment, no network."""

import unittest

from demo_module_d import create_descriptor_from_d, create_message_from_d, foo

EXPECTED_MESSAGE = (
    "message from module-d (message from module-c (message from module-a, message from module-b))"
)


class DemoModuleDTest(unittest.TestCase):
    def test_message_composes_the_whole_dependency_chain(self):
        self.assertEqual(create_message_from_d(), EXPECTED_MESSAGE)

    def test_foo(self):
        self.assertEqual(foo(), "foo() from module-d")

    def test_descriptor(self):
        self.assertEqual(create_descriptor_from_d(), {"module": "d", "message": EXPECTED_MESSAGE})


if __name__ == "__main__":
    unittest.main()
