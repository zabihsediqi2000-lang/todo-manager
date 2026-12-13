"""Einstiegspunkt der Weboberfläche: ``todo-web`` oder ``python -m todo_manager.web_main``.

``main`` ist die Composition Root für die Weboberfläche (wie ``__main__.main`` für die
Kommandozeile): Nur hier werden die konkreten Klassen erzeugt und zusammengesteckt.
"""

# Typangaben wie „int | None“ werden erst bei Bedarf ausgewertet (übliche Python-Praxis)
from __future__ import annotations

# Standardbibliothek: argparse = Optionen lesen, sys = Ausgabe und Exit-Code,
# webbrowser = Browser öffnen, Sequence = Typangabe
import argparse
import sys
import webbrowser
from collections.abc import Sequence

# Die eigenen Bausteine, die hier zusammengesteckt werden (eine Zeile je Schicht)
from todo_manager.clock import SystemClock
from todo_manager.repository import JsonTaskRepository, default_data_path
from todo_manager.service import TaskService
from todo_manager.web import DEFAULT_PORT, HOST, WebInterface, make_server

# Höchste Portnummer, die es gibt
MAX_PORT = 65535


def _port(text: str) -> int:
    """Prüft die Portangabe; 0 wählt einen freien Port."""
    # isascii verhindert, dass Zeichen wie „²“ als Ziffer durchgehen (Review #74)
    if text.isascii() and text.isdigit() and int(text) <= MAX_PORT:
        # Gültig: als Zahl zurückgeben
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
    # Schritt 1: Optionen --port und --kein-browser lesen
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

    # Schritt 2: Bausteine zusammenstecken und Server starten. Dieselben wie in
    # __main__.py, nur mit der Weboberfläche statt der
    # Kommandozeile davor (CR-02). Beide Oberflächen benutzen dieselbe Datendatei.
    service = TaskService(JsonTaskRepository(default_data_path()), SystemClock())
    try:
        server = make_server(WebInterface(service), args.port)
    except OSError:
        # Port schon belegt: meist läuft todo-web bereits (#45, #84)
        # Einen anderen Port vorschlagen, der nicht der belegte ist
        other = 8002 if args.port == 8001 else 8001
        print(
            f"Port {args.port} ist belegt. Läuft todo-web schon? Dann einfach "
            f"http://{HOST}:{args.port}/ im Browser öffnen. Sonst einen anderen Port wählen, "
            f"z. B. todo-web --port {other}",
            file=sys.stderr,
        )
        return 1
    # Schritt 3: Adresse ausgeben (bei Port 0 steht hier der wirklich gewählte Port)
    url = f"http://{HOST}:{server.server_address[1]}/"
    print(f"To-do-Manager läuft unter {url}")
    print("Beenden mit Strg+C.")
    # Schritt 4: Browser öffnen, außer --kein-browser wurde angegeben
    if not args.kein_browser:
        webbrowser.open(url)  # AK-13.1: Browser öffnet sich von selbst
    try:
        server.serve_forever()  # wartet auf Anfragen, bis Strg+C gedrückt wird
    except KeyboardInterrupt:
        print("Beendet.")  # M-06: sauberes Ende statt englischer Fehlermeldung
    finally:
        server.server_close()  # Port sofort wieder freigeben
    return 0


if __name__ == "__main__":
    # Nur beim Start als Programm; der Exit-Code geht an die Shell
    sys.exit(main())
