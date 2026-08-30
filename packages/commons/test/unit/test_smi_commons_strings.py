"""Unit tier: pure in-process functions, no files, no environment."""

import unittest

from smi_commons.strings import (
    find_named_placeholders,
    resolve_placeholders,
    split_and_trim,
    to_boolean,
    to_float,
    to_int,
)


class StringsTest(unittest.TestCase):
    def test_split_and_trim(self):
        self.assertEqual(split_and_trim(" a, b ,,c "), ["a", "b", "c"])
        self.assertEqual(split_and_trim(None), [])
        self.assertEqual(split_and_trim("   "), [])

    def test_to_boolean(self):
        for word in ("true", "YES", "on", "1"):
            self.assertTrue(to_boolean(word, False))
        for word in ("false", "No", "off", "0"):
            self.assertFalse(to_boolean(word, True))
        self.assertTrue(to_boolean("maybe", True))

    def test_to_int_and_float_fall_back_to_the_default(self):
        self.assertEqual(to_int(" 42 ", 1), 42)
        self.assertEqual(to_int("forty-two", 1), 1)
        self.assertEqual(to_float("2.5", 1.0), 2.5)
        self.assertEqual(to_float("x", 1.0), 1.0)

    def test_placeholders(self):
        text = "a=${A} b=${B} a2=${A}"
        self.assertEqual(find_named_placeholders(text), ["A", "B"])
        self.assertEqual(resolve_placeholders(text, {"A": "1"}), "a=1 b=${B} a2=1")


if __name__ == "__main__":
    unittest.main()
