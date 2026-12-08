"""Integrationstests der Weboberfläche über echtes HTTP mit allen Schichten (CR-02).

Ein echter Server auf einem freien Port von ``127.0.0.1`` arbeitet mit einer
temporären JSON-Datei; die echte Datendatei des Nutzers wird nie berührt.
"""

import http.client
import threading
from urllib.parse import urlencode

import pytest

from todo_manager.clock import SystemClock
from todo_manager.repository import JsonTaskRepository
from todo_manager.service import TaskService
from todo_manager.web import WebInterface, make_server


@pytest.fixture
def server(tmp_path):
    service = TaskService(JsonTaskRepository(tmp_path / "tasks.json"), SystemClock())
    httpd = make_server(WebInterface(service), port=0)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield httpd
    httpd.shutdown()
    httpd.server_close()


def request(server, method, path, form=None, headers=None):
    """Schickt eine Anfrage und liefert (Status, Header, Text)."""
    port = server.server_address[1]
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    body = urlencode(form).encode() if form is not None else None
    all_headers = {"Content-Type": "application/x-www-form-urlencoded", **(headers or {})}
    connection.request(method, path, body=body, headers=all_headers)
    response = connection.getresponse()
    result = response.status, dict(response.getheaders()), response.read().decode("utf-8")
    connection.close()
    return result


def test_server_listens_only_on_localhost_nfr_05(server):
    assert server.server_address[0] == "127.0.0.1"


def test_create_and_list_over_http_with_file_ak_11_1(server, tmp_path):
    status, headers, _ = request(server, "POST", "/aufgaben", {"titel": "Einkaufen"})
    assert status == 303
    assert headers["Location"] == "/?erfolg=angelegt&id=1"
    status, _, body = request(server, "GET", headers["Location"])
    assert status == 200
    assert "Aufgabe 1 angelegt." in body
    assert "Einkaufen" in (tmp_path / "tasks.json").read_text(encoding="utf-8")


def test_pages_are_utf8_with_security_headers(server):
    status, headers, body = request(server, "GET", "/")
    assert status == 200
    assert headers["Content-Type"] == "text/html; charset=utf-8"
    assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert "Keine Aufgaben vorhanden." in body


def test_post_from_own_page_is_accepted(server):
    origin = f"http://127.0.0.1:{server.server_address[1]}"
    status, _, _ = request(server, "POST", "/aufgaben", {"titel": "A"}, {"Origin": origin})
    assert status == 303


def test_post_from_foreign_page_is_rejected(server, tmp_path):
    status, _, body = request(
        server, "POST", "/aufgaben", {"titel": "A"}, {"Origin": "https://boese.example"}
    )
    assert status == 403
    assert "fremden Seite" in body
    assert not (tmp_path / "tasks.json").exists()


def test_request_with_foreign_host_name_is_rejected(server):
    status, _, _ = request(server, "GET", "/", headers={"Host": "boese.example"})
    assert status == 403


def test_too_large_form_is_rejected(server, tmp_path):
    status, _, _ = request(server, "POST", "/aufgaben", {"titel": "x" * 70_000})
    assert status == 413
    assert not (tmp_path / "tasks.json").exists()
