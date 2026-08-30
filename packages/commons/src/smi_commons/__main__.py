"""``python -m smi_commons [--smi-config-paths ...] [--smi-profiles ...] [--smi-<key> ...]``
prints the resolved configuration as JSON - the same loading every application using
this library does, so a deployment can be inspected before the application is started."""

from __future__ import annotations

import json
import sys

from smi_commons.config import Application


def main(argv: list[str] | None = None) -> None:
    application = Application(sys.argv[1:] if argv is None else argv)
    print(json.dumps(application.as_dict(), indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
