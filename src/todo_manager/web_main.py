"""Einstiegspunkt der Weboberfläche: ``todo-web`` oder ``python -m todo_manager.web_main``.

``main`` ist die Composition Root für die Weboberfläche (wie ``__main__.main`` für die
Kommandozeile): Nur hier werden die konkreten Klassen erzeugt und zusammengesteckt.
"""

from __future__ import annotations

import argparse
import sys
import webbrowser
from collections.abc import Sequence

from todo_manager.clock import SystemClock
from todo_manager.repository import JsonTaskRepository, default_data_path
from todo_manager.service import TaskService
from todo_manager.web import DEFAULT_PORT, HOST, WebInterface, make_server

MAX_PORT = 65535


def _port(text: str) -> int:
    """Prüft die Portangabe; 0 wählt einen freien Port."""
    if text.isascii() and text.isdigit() and int(text) <= MAX_PORT:
        return int(text)
    raise argparse.ArgumentTypeError(
        f"ungültiger Port „{text}“. Erwartet wird eine Zahl von 0 bis {MAX_PORT}, z. B. 8001."
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Startet den Webserver und öffnet den Browser.

    Args:
        argv: Argumente ohne Programmnamen; ``None`` bedeutet die Argumente des Aufrufs.

    Returns:
        Exit-Code: 0 nach Beenden mit Strg+C, 1 wenn der Port belegt ist.
    """
    parser = argparse.ArgumentParser(
        prog="todo-web", description="Startet den To-do-Manager im Browser."
    )
    parser.add_argument(
        "--port", type=_port, default=DEFAULT_PORT, help=f"Port (Standard: {DEFAULT_PORT})"
    )
    parser.add_argument(
        "--kein-browser", action="store_true", help="Browser nicht automatisch öffnen"
    )
    args = parser.parse_args(argv)

    service = TaskService(JsonTaskRepository(default_data_path()), SystemClock())
    try:
        server = make_server(WebInterface(service), args.port)
    except OSError:
        other = 8002 if args.port == 8001 else 8001
        print(
            f"Port {args.port} ist belegt. Läuft todo-web schon? Dann einfach "
            f"http://{HOST}:{args.port}/ im Browser öffnen. Sonst einen anderen Port wählen, "
            f"z. B. todo-web --port {other}",
            file=sys.stderr,
        )
        return 1
    url = f"http://{HOST}:{server.server_address[1]}/"
    print(f"To-do-Manager läuft unter {url}")
    print("Beenden mit Strg+C.")
    if not args.kein_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Beendet.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
