"""The module's HTTP endpoint: serves the bundled web/ page on the port from the
module's configuration (smi.server.port). python -m demo_module_d runs it; the
integration and e2e tiers run against instances started this way by
the pre steps (scripts/pre_integration_test.py, pre_e2e_test.py), not against code hosted
inside the test runner."""

from __future__ import annotations

import logging
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from demo_module_d import config

WEB_DIR = Path(__file__).parent / "web"
HOST = "127.0.0.1"


def create_server(port: int, host: str = HOST) -> ThreadingHTTPServer:
    handler = partial(SimpleHTTPRequestHandler, directory=str(WEB_DIR))
    return ThreadingHTTPServer((host, port), handler)


def serve(argv: list[str] | None = None) -> None:
    application = config(argv)
    logging.basicConfig(level=str(application.get("smi.log.level", "info")).upper())
    port = int(application.get("smi.server.port"))
    server = create_server(port)
    logging.getLogger(__name__).info(
        "demo_module_d serving %s on http://%s:%s/ (profiles %s)",
        WEB_DIR,
        HOST,
        port,
        application.profiles,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
