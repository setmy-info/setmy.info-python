"""Unit tier for ``smi_commons.config``'s pure helpers (the file-reading half is the
integration tier)."""

import unittest

from smi_commons.config import (
    application_files,
    cli_list,
    environment_list,
    find_last_not_none_and_empty,
    merge_config,
    merge_dicts,
)


class ConfigFunctionsTest(unittest.TestCase):
    def test_environment_and_cli_lists(self):
        self.assertEqual(
            environment_list({"SMI_PROFILES": "dev, ci"}, "SMI_PROFILES"), ["dev", "ci"]
        )
        self.assertEqual(environment_list({}, "SMI_PROFILES"), [])
        self.assertEqual(cli_list(["--smi-profiles", "a,b"], "--smi-profiles"), ["a", "b"])
        self.assertEqual(cli_list([], "--smi-profiles"), [])

    def test_find_last_not_none_and_empty(self):
        self.assertEqual(find_last_not_none_and_empty(["local"], [], None), ["local"])
        self.assertEqual(find_last_not_none_and_empty(["local"], ["dev"], []), ["dev"])
        self.assertEqual(find_last_not_none_and_empty(["local"], ["dev"], ["ci"]), ["ci"])
        self.assertEqual(find_last_not_none_and_empty(None, []), [])

    def test_merge_dicts_is_deep_and_right_wins_except_none(self):
        left = {"a": {"x": 1, "y": 2}, "b": 1, "c": [1]}
        right = {"a": {"y": 3, "z": 4}, "b": None, "c": [2], "d": 5}
        self.assertEqual(
            merge_dicts(left, right), {"a": {"x": 1, "y": 3, "z": 4}, "b": 1, "c": [2], "d": 5}
        )
        self.assertEqual(left, {"a": {"x": 1, "y": 2}, "b": 1, "c": [1]})
        self.assertEqual(merge_config([{"a": 1}, {"b": 2}, {"a": 3}]), {"a": 3, "b": 2})

    def test_application_files_order(self):
        self.assertEqual(
            application_files(["dev"]),
            [
                "application.json",
                "application.yml",
                "application.yaml",
                "application-dev.json",
                "application-dev.yml",
                "application-dev.yaml",
            ],
        )


if __name__ == "__main__":
    unittest.main()
