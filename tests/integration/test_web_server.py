"""Integrationstests der Weboberfläche über echtes HTTP mit allen Schichten (CR-02).

Ein echter Server auf einem freien Port von ``127.0.0.1`` arbeitet mit einer
temporären JSON-Datei; die echte Datendatei des Nutzers wird nie berührt.

Teststufe: Integrationstest über echtes HTTP (Testkonzept 1.2). Hier werden auch die
Schutzmaßnahmen geprüft: nur 127.0.0.1, fremde Seiten abgelehnt, zu große Eingaben.

Entstanden am 08.12.2026 (#26, v0.3); Regressionstest für #49. Formular, das kürzer ist
als angekündigt, ergänzt am 15.12.2026 (#114).
"""

import http.client
import socket
import threading
from urllib.parse import urlencode

import pytest

from todo_manager.__main__ import main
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


def test_open_idle_connection_does_not_block_other_requests(server):
    """#49: Chrome öffnet Verbindungen vorab, ohne etwas zu schicken.

    Vorher wartete der Server auf diese leere Verbindung, und jede weitere Anfrage hing
    (im Browser: leeres Fenster, das endlos lädt).
    """
    with socket.create_connection(server.server_address, timeout=5):
        status, _, body = request(server, "GET", "/")
    assert status == 200
    assert "Neue Aufgabe" in body


def test_create_and_list_over_http_with_file_ak_11_1(server, tmp_path):
    status, headers, _ = request(server, "POST", "/aufgaben", {"titel": "Einkaufen"})
    assert status == 303
    assert headers["Location"] == "/?erfolg=angelegt&id=1"
    status, _, body = request(server, "GET", headers["Location"])
    assert status == 200
    assert "Aufgabe 1 angelegt." in body
    assert "Einkaufen" in (tmp_path / "tasks.json").read_text(encoding="utf-8")


def test_start_page_shows_list_and_form_ak_13_1(server):
    status, _, body = request(server, "GET", "/")
    assert status == 200
    assert '<form method="post" action="/aufgaben"' in body
    assert 'name="titel"' in body
    assert "Keine Aufgaben vorhanden." in body


def test_task_from_browser_appears_in_command_line_ak_13_2(server, tmp_path, monkeypatch, capsys):
    status, _, _ = request(server, "POST", "/aufgaben", {"titel": "Steuer abgeben"})
    assert status == 303
    monkeypatch.setenv("TODO_MANAGER_FILE", str(tmp_path / "tasks.json"))
    assert main(["liste"]) == 0
    assert "Steuer abgeben" in capsys.readouterr().out


def test_pages_are_utf8_with_security_headers(server):
    status, headers, body = request(server, "GET", "/")
    assert status == 200
    assert headers["Content-Type"] == "text/html; charset=utf-8"
    assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]
    assert headers["X-Content-Type-Options"] == "nosniff"
    # Regressionstest: Mit „no-referrer“ schicken Browser „Origin: null“, und die eigenen
    # Formulare wurden als fremd abgelehnt (gefundener Fehler, siehe Testbericht).
    assert headers["Referrer-Policy"] == "same-origin"
    assert "Keine Aufgaben vorhanden." in body


def test_post_from_own_page_is_accepted(server):
    origin = f"http://127.0.0.1:{server.server_address[1]}"
    status, _, _ = request(server, "POST", "/aufgaben", {"titel": "A"}, {"Origin": origin})
    assert status == 303


def test_post_from_foreign_page_is_rejected_ak_13_4(server, tmp_path):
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


def raw_request(server, data: bytes) -> bytes:
    """Schickt eine selbst gebaute Anfrage und liefert die Antwort, höchstens nach 5 s."""
    with socket.create_connection(server.server_address, timeout=5) as connection:
        connection.sendall(data)
        return connection.recv(65536)


@pytest.mark.parametrize("length", ["abc", "-5"])
def test_invalid_content_length_gives_400(server, tmp_path, length):
    """Vorher: „abc“ ließ den Thread abstürzen, „-5“ las bis zum Abbruch (Review #74)."""
    port = server.server_address[1]
    answer = raw_request(
        server,
        f"POST /aufgaben HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
        f"Content-Length: {length}\r\n\r\ntitel=x".encode(),
    )
    assert answer.startswith(b"HTTP/1.0 400")
    assert not (tmp_path / "tasks.json").exists()


def test_too_large_form_that_ends_early_is_rejected(server, tmp_path):
    """Der Browser schickt weniger als angekündigt: Das Wegwerfen hört dann auf.

    Prüft den Abbruch in ``_discard_body`` (``web.py``): Danach kommt trotzdem die
    Fehlerseite „Zu groß“, und nichts wird gespeichert.
    """
    port = server.server_address[1]
    with socket.create_connection(server.server_address, timeout=5) as connection:
        connection.sendall(
            f"POST /aufgaben HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\n"
            f"Content-Length: 1000000\r\n\r\ntitel=x".encode()
        )
        connection.shutdown(socket.SHUT_WR)  # angekündigt 1.000.000 Byte, geschickt 7
        answer = connection.recv(65536)
    assert answer.startswith(b"HTTP/1.0 413")
    assert not (tmp_path / "tasks.json").exists()
