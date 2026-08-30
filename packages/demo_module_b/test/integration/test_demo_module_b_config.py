"""Integration tier: the public API surface, the bundled configuration files and the
environment - real files read, real (patched) environment variables."""

import os
import unittest
from unittest import mock

from demo_module_b import config


class ConfigTest(unittest.TestCase):
    def setUp(self):
        # Independent of the environment the test runner itself has (CI sets SMI_PROFILES=ci):
        # every test below states its own environment.
        patcher = mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in ("SMI_PROFILES", "SMI_SERVER_PORT", "SMI_LOG_LEVEL", "SMI_API_BASE_URL"):
            os.environ.pop(name, None)

    def test_bundled_defaults_under_the_local_profile(self):
        application = config()
        self.assertEqual(application.name, "demo_module_b")
        self.assertEqual(application.profiles, ["local"])
        self.assertEqual(application.get("smi.server.port"), 48011)
        self.assertEqual(application.get("smi.log.level"), "debug")

    def test_profile_from_the_environment(self):
        with mock.patch.dict(os.environ, {"SMI_PROFILES": "ci"}):
            self.assertEqual(config().get("smi.log.level"), "info")
        with mock.patch.dict(os.environ, {"SMI_PROFILES": "live"}):
            self.assertEqual(config().get("smi.api.baseUrl"), "https://api.setmy.info")

    def test_environment_then_cli_override_the_port(self):
        with mock.patch.dict(os.environ, {"SMI_SERVER_PORT": "48911"}):
            self.assertEqual(config().get("smi.server.port"), 48911)
            self.assertEqual(config(["--smi-server-port", "48912"]).get("smi.server.port"), 48912)


if __name__ == "__main__":
    unittest.main()
