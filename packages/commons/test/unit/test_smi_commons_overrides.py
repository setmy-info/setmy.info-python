"""Unit tier for the override layer - resolution is exercised through ``collect``'s lookup
seam, never the real environment."""

import unittest

from smi_commons.overrides import (
    all_cli_option_names,
    apply_overrides,
    cli_option_names,
    cli_overrides,
    coerce_like,
    collect,
    environment_overrides,
    environment_variable_names,
    find_option_value,
    get_in,
    leaf_paths,
)

CONFIG = {
    "application": {"name": "demo"},
    "smi": {
        "server": {"port": 8080, "secure": False},
        "apiBaseUrl": "http://localhost",
        "tags": ["a"],
        "ratio": 0.5,
        "empty": {},
    },
}


class OverridesTest(unittest.TestCase):
    def test_leaf_paths_restricted_to_root_keys(self):
        self.assertEqual(
            leaf_paths(CONFIG, ["smi"]),
            [
                ("smi", "server", "port"),
                ("smi", "server", "secure"),
                ("smi", "apiBaseUrl"),
                ("smi", "tags"),
                ("smi", "ratio"),
                ("smi", "empty"),
            ],
        )
        self.assertIn(("application", "name"), leaf_paths(CONFIG, None))

    def test_name_variants(self):
        self.assertEqual(environment_variable_names(("smi", "server", "port")), ["SMI_SERVER_PORT"])
        self.assertEqual(
            environment_variable_names(("smi", "apiBaseUrl")),
            ["SMI_API_BASE_URL", "SMI_APIBASEURL"],
        )
        self.assertEqual(
            cli_option_names(("smi", "apiBaseUrl")), ["--smi-api-base-url", "--smi-apibaseurl"]
        )
        self.assertEqual(
            cli_option_names(
                (
                    "smi",
                    "some.key",
                )
            ),
            ["--smi-some-key"],
        )
        self.assertIn("--smi-server-port", all_cli_option_names(CONFIG))
        self.assertNotIn("--application-name", all_cli_option_names(CONFIG))

    def test_coerce_like_follows_the_current_type(self):
        self.assertIs(coerce_like(False, "true"), True)
        self.assertEqual(coerce_like(8080, "9090"), 9090)
        self.assertEqual(coerce_like(8080, "nope"), 8080)
        self.assertEqual(coerce_like(0.5, "0.75"), 0.75)
        self.assertEqual(coerce_like(["a"], "b, c"), ["b", "c"])
        self.assertEqual(coerce_like("text", "other"), "other")
        self.assertEqual(coerce_like(None, "value"), "value")

    def test_collect_uses_the_first_present_candidate(self):
        lookup = {"SMI_APIBASEURL": "flat", "SMI_API_BASE_URL": "snake", "SMI_SERVER_PORT": "1"}
        result = collect(CONFIG, ["smi"], environment_variable_names, lookup.get)
        self.assertEqual(result, {("smi", "apiBaseUrl"): "snake", ("smi", "server", "port"): 1})

    def test_environment_overrides_skip_reserved_variables(self):
        config = {"smi": {"profiles": ["local"], "server": {"port": 1}}}
        result = environment_overrides(config, {"SMI_PROFILES": "dev", "SMI_SERVER_PORT": "2"})
        self.assertEqual(result, {("smi", "server", "port"): 2})

    def test_find_option_value_forms_and_last_wins(self):
        argv = ["--smi-server-port", "1", "--smi-server-port=2", "--other"]
        self.assertEqual(find_option_value(argv, "--smi-server-port"), "2")
        self.assertIsNone(find_option_value(argv, "--missing"))
        self.assertIsNone(find_option_value(["--flag"], "--flag"))

    def test_cli_overrides_and_apply_do_not_mutate_the_source(self):
        result = cli_overrides(CONFIG, ["--smi-server-secure", "yes", "--smi-tags=x,y"])
        applied = apply_overrides(CONFIG, result)
        self.assertEqual(get_in(applied, ("smi", "server", "secure")), True)
        self.assertEqual(get_in(applied, ("smi", "tags")), ["x", "y"])
        self.assertEqual(get_in(CONFIG, ("smi", "server", "secure")), False)
        self.assertEqual(get_in(CONFIG, ("smi", "nope", "deeper"), "default"), "default")


if __name__ == "__main__":
    unittest.main()
