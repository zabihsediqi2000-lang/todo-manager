"""Einstiegspunkt des To-do-Managers: ``todo`` oder ``python -m todo_manager``.

``main`` ist die Composition Root (Architektur 3.3): Nur hier werden die konkreten
Klassen erzeugt und zusammengesteckt.
"""

# Typangaben wie „int | None“ werden erst bei Bedarf ausgewertet (übliche Python-Praxis)
from __future__ import annotations

# Standardbibliothek: os = Umgebungsvariablen (Mail), sys = Ein-/Ausgabe und Exit-Code
import os
import sys
from collections.abc import Sequence

# Die eigenen Bausteine aller Schichten; nur diese Datei kennt sie alle (Composition Root)
from todo_manager.cli import CommandLineInterface
from todo_manager.clock import SystemClock
from todo_manager.mail import MailSettings, SmtpMailer
from todo_manager.repository import JsonTaskRepository, default_data_path
from todo_manager.service import TaskService


def main(argv: Sequence[str] | None = None) -> int:
    """Startet das Programm.

    Args:
        argv: Argumente ohne Programmnamen; ``None`` bedeutet die Argumente des Aufrufs.

    Returns:
        Exit-Code (0 = Erfolg, 1 = fachlicher Fehler, 2 = falsche Befehlssyntax).
    """
    # Von unten nach oben zusammenstecken (Dependency Injection, ADR-004): Der Service
    # bekommt die echte Datei und die echte Uhr. In den Tests stecken stattdessen
    # Attrappen aus tests/doubles.py darin, der Service merkt keinen Unterschied.
    service = TaskService(JsonTaskRepository(default_data_path()), SystemClock())
    cli = CommandLineInterface(
        service,
        input,  # Eingabe für die Löschbestätigung (REQ-09); im Test eine feste Antwort
        sys.stdout,
        sys.stderr,  # Fehlermeldungen getrennt von der normalen Ausgabe
        # CR-04: Der Mailer wird erst erzeugt, wenn „erinnern --mail“ ihn braucht. So
        # stören fehlende Mail-Einstellungen bei allen anderen Befehlen nicht.
        mailer_factory=lambda: SmtpMailer(MailSettings.from_env(os.environ)),
    )
    # Befehl ausführen; sys.argv[1:] = alles nach „todo“, z. B. ["liste"]
    return cli.run(sys.argv[1:] if argv is None else argv)


if __name__ == "__main__":
    # Nur beim Start als Programm; der Exit-Code geht an die Shell (0, 1 oder 2)
    sys.exit(main())
