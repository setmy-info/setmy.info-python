"""Integration tier: the public ``Application`` API against real config files under
``test/resources`` and a real (patched) environment."""

import os
import unittest
from pathlib import Path
from unittest import mock

from smi_commons import Application

RESOURCES = Path(__file__).resolve().parent.parent / "resources"
EXTRA = RESOURCES / "extra"
OPTIONAL = RESOURCES / "optional"


def load(argv=(), environment=None, **kwargs):
    return Application(
        list(argv), config_paths=[RESOURCES], environment=environment or {}, **kwargs
    )


class ApplicationTest(unittest.TestCase):
    def test_default_profile_local_layers_over_application_yaml(self):
        application = load()
        self.assertEqual(application.profiles, ["local"])
        self.assertEqual(application.name, "commons-test")
        self.assertEqual(application.get("smi.server.port"), 8080)
        self.assertEqual(application.get("smi.log.level"), "debug")
        self.assertEqual(
            [path.name for path, _ in application.loaded_files],
            ["application.yaml", "application-local.yaml"],
        )

    def test_profile_from_environment_then_cli_replaces_the_list(self):
        from_environment = load(environment={"SMI_PROFILES": "dev"})
        self.assertEqual(from_environment.profiles, ["dev"])
        self.assertEqual(from_environment.get("smi.server.port"), 8081)
        # json before yaml from the same directory: yaml wins for the shared key
        self.assertEqual(from_environment.get("smi.log.level"), "warning")
        self.assertTrue(from_environment.get("smi.fromJson"))

        from_cli = load(["--smi-profiles", "local"], environment={"SMI_PROFILES": "dev"})
        self.assertEqual(from_cli.profiles, ["local"])
        self.assertEqual(from_cli.get("smi.server.port"), 8080)

    def test_config_paths_from_environment_and_cli_are_appended(self):
        application = load(
            ["--smi-config-paths", str(EXTRA)], environment={"SMI_CONFIG_PATHS": str(EXTRA)}
        )
        self.assertEqual(application.config_paths, [str(RESOURCES), str(EXTRA), str(EXTRA)])
        self.assertTrue(application.get("smi.server.secure"))
        self.assertEqual(application.get("smi.extra"), "from extra path")

    def test_optional_files_from_environment_then_cli(self):
        application = load(
            ["--smi-optional-config-files", str(OPTIONAL / "optional.json")],
            environment={"SMI_OPTIONAL_CONFIG_FILES": str(OPTIONAL / "optional.yaml")},
        )
        self.assertEqual(application.get("smi.server.port"), 9000)
        self.assertEqual(application.get("smi.tags"), ["gamma"])
        missing = load(environment={"SMI_OPTIONAL_CONFIG_FILES": str(OPTIONAL / "nope.yaml")})
        self.assertEqual(missing.get("smi.server.port"), 8080)

    def test_placeholders_resolve_from_the_environment_or_stay_literal(self):
        self.assertEqual(load(environment={"SMI_TEST_HOME": "/srv"}).get("smi.home"), "/srv")
        self.assertEqual(load().get("smi.home"), "${SMI_TEST_HOME}")

    def test_environment_overrides_then_cli_overrides_win(self):
        environment = {
            "SMI_SERVER_PORT": "9090",
            "SMI_API_BASE_URL": "http://env",
            "SMI_RATIO": "0.75",
        }
        application = load(["--smi-server-port=9091", "--smi-tags", "x,y"], environment=environment)
        self.assertEqual(application.get("smi.server.port"), 9091)
        self.assertEqual(application.get("smi.apiBaseUrl"), "http://env")
        self.assertEqual(application.get("smi.ratio"), 0.75)
        self.assertEqual(application.get("smi.tags"), ["x", "y"])
        self.assertEqual(application.environment_overrides[("smi", "server", "port")], 9090)
        self.assertEqual(application.cli_overrides[("smi", "server", "port")], 9091)

    def test_only_existing_keys_under_smi_are_overridable(self):
        application = load(["--smi-new-key", "x"], environment={"APPLICATION_NAME": "hacked"})
        self.assertIsNone(application.get("smi.new.key"))
        self.assertEqual(application.name, "commons-test")
        everything = load(environment={"APPLICATION_NAME": "renamed"}, override_root_keys=None)
        self.assertEqual(everything.name, "renamed")

    def test_name_resolution_order(self):
        self.assertEqual(load(environment={"SMI_NAME": "from-env"}).name, "from-env")
        self.assertEqual(
            load(["--smi-name", "from-cli"], environment={"SMI_NAME": "from-env"}).name, "from-cli"
        )
        self.assertEqual(Application([], config_paths=[EXTRA], environment={}).name, "default")

    def test_defaults_read_the_process_environment_and_argv(self):
        with mock.patch.dict(os.environ, {"SMI_PROFILES": "dev"}):
            application = Application([], config_paths=[RESOURCES])
        self.assertEqual(application.profiles, ["dev"])
        self.assertEqual(application.get("missing.key", "fallback"), "fallback")
        summary = application.as_dict()
        self.assertEqual(summary["name"], "commons-test")
        self.assertEqual(summary["configuration"]["smi"]["server"]["port"], 8081)


if __name__ == "__main__":
    unittest.main()
