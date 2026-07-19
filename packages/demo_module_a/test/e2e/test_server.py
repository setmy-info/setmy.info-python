"""§7.5: at least one e2e test makes a real request against the running
instance started by pre_e2e_test.py (pre_e2e.py -> pre_it.py -> starts
scripts/http_server.py), not just re-imports the built code."""

import urllib.request

BASE_URL = "http://127.0.0.1:48001"


def test_e2e_server_serves_the_web_page():
    with urllib.request.urlopen(f"{BASE_URL}/") as response:
        body = response.read().decode("utf-8")
        assert response.status == 200
        assert "Module A web example" in body
