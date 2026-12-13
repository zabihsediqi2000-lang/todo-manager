"""Tests für den Start der Weboberfläche über ``web_main.main`` (``todo-web``, AK-13.1).

Der Browser wird nicht wirklich geöffnet und der Server nicht dauerhaft gestartet:
``webbrowser.open`` wird aufgezeichnet, ``serve_forever`` simuliert ein Strg+C.

Teststufe: Systemtest (Testkonzept 1.2).

Entstanden am 08.12.2026 (#31, v0.3); zweiter Server auf demselben Port (#45), Hinweis bei
belegtem Port (#84).
"""

import socket
from http.server import HTTPServer

import pytest

from todo_manager import web_main
from todo_manager.web import WebInterface, make_server


@pytest.fixture(autouse=True)
def data_file(tmp_path, monkeypatch):
    monkeypatch.setenv("TODO_MANAGER_FILE", str(tmp_path / "tasks.json"))


@pytest.fixture
def opened(monkeypatch):
    """Adressen, die das Programm im Browser öffnen wollte."""
    urls: list[str] = []
    monkeypatch.setattr(web_main.webbrowser, "open", urls.append)

    def stop_with_ctrl_c(self):
        raise KeyboardInterrupt

    monkeypatch.setattr(HTTPServer, "serve_forever", stop_with_ctrl_c)
    return urls


def test_start_prints_address_opens_browser_and_ends_with_ctrl_c_ak_13_1(opened, capsys):
    assert web_main.main(["--port", "0"]) == 0
    out = capsys.readouterr().out
    assert "To-do-Manager läuft unter http://127.0.0.1:" in out
    assert "Beenden mit Strg+C." in out
    assert out.rstrip().endswith("Beendet.")
    assert len(opened) == 1
    assert opened[0].startswith("http://127.0.0.1:")


def test_option_kein_browser_does_not_open_browser(opened):
    assert web_main.main(["--port", "0", "--kein-browser"]) == 0
    assert opened == []


def test_port_in_use_gives_hint_and_exit_code_1(opened, capsys):
    with socket.socket() as blocker:
        blocker.bind(("127.0.0.1", 0))
        blocker.listen()
        port = blocker.getsockname()[1]
        assert web_main.main(["--port", str(port)]) == 1
    err = capsys.readouterr().err
    assert f"Port {port} ist belegt." in err
    # #84: Meist läuft todo-web schon; dann hilft die Adresse mehr als ein neuer Port
    assert f"Läuft todo-web schon? Dann einfach http://127.0.0.1:{port}/ im Browser öffnen." in err
    assert "todo-web --port 8001" in err
    assert opened == []


def test_port_8001_in_use_suggests_another_port(monkeypatch, opened, capsys):
    def busy(*args):
        raise OSError("Port belegt")

    monkeypatch.setattr(web_main, "make_server", busy)
    assert web_main.main(["--port", "8001"]) == 1
    assert "todo-web --port 8002" in capsys.readouterr().err


def test_second_todo_web_on_same_port_is_rejected(opened, capsys):
    """#45: Unter Windows lief ein zweiter ``todo-web`` unbemerkt auf demselben Port.

    Anders als im Test oben blockiert hier ein echter Server von ``todo-web`` den Port,
    also mit denselben Socket-Optionen wie beim zweiten Start.
    """
    first = make_server(WebInterface(None), 0)  # type: ignore[arg-type]
    try:
        port = first.server_address[1]
        assert web_main.main(["--port", str(port)]) == 1
    finally:
        first.server_close()
    assert f"Port {port} ist belegt." in capsys.readouterr().err
    assert opened == []


@pytest.mark.parametrize("port", ["70000", "-1", "acht"])
def test_invalid_port_gives_german_hint_and_exit_code_2(opened, capsys, port):
    """Vorher endete „--port 70000“ mit einem englischen OverflowError (Review #74)."""
    with pytest.raises(SystemExit) as exit_:
        web_main.main(["--port", port])
    assert exit_.value.code == 2
    assert "Erwartet wird eine Zahl von 0 bis 65535" in capsys.readouterr().err
    assert opened == []
