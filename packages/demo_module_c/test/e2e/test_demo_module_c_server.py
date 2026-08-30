"""E2E tier: a real HTTP request against the module's own running instance, started by
``scripts/pre_e2e_test.py`` (python -m demo_module_c) before this tier and stopped after
it. The port is read the same way the instance itself read it."""

import unittest
import urllib.request

from demo_module_c import config


class ServerTest(unittest.TestCase):
    def test_the_running_instance_serves_the_web_page(self):
        port = config().get("smi.server.port")
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as response:
            body = response.read().decode("utf-8")
        self.assertEqual(response.status, 200)
        self.assertIn("Module C web example", body)


if __name__ == "__main__":
    unittest.main()
