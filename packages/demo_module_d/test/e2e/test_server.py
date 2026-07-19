import urllib.request

BASE_URL = "http://127.0.0.1:48031"


def test_e2e_server_serves_the_web_page():
    with urllib.request.urlopen(f"{BASE_URL}/") as response:
        body = response.read().decode("utf-8")
        assert response.status == 200
        assert "Module D web example" in body
