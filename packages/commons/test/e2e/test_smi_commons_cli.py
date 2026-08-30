"""E2E tier: the library driven end to end as a real process - ``python -m smi_commons``
with a real environment and real command line, the way a deployed application uses it."""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

RESOURCES = Path(__file__).resolve().parent.parent / "resources"


def run_cli(*arguments, **environment):
    result = subprocess.run(
        [sys.executable, "-m", "smi_commons", "--smi-config-paths", str(RESOURCES), *arguments],
        capture_output=True,
        text=True,
        check=True,
        env={**os.environ, **environment},
        cwd=RESOURCES.parent,
    )
    return json.loads(result.stdout)


class CliTest(unittest.TestCase):
    def test_environment_overrides_the_files_and_cli_overrides_the_environment(self):
        from_environment = run_cli("--smi-profiles", "dev", SMI_SERVER_PORT="9090")
        self.assertEqual(from_environment["profiles"], ["dev"])
        self.assertEqual(from_environment["configuration"]["smi"]["server"]["port"], 9090)

        from_cli = run_cli(
            "--smi-profiles", "dev", "--smi-server-port", "9091", SMI_SERVER_PORT="9090"
        )
        self.assertEqual(from_cli["configuration"]["smi"]["server"]["port"], 9091)
        self.assertEqual(from_cli["cliOverrides"], {"smi.server.port": 9091})
        self.assertEqual(from_cli["name"], "commons-test")


if __name__ == "__main__":
    unittest.main()
