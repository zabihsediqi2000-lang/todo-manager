"""Einstiegspunkt des To-do-Managers: ``todo`` oder ``python -m todo_manager``.

``main`` ist die Composition Root (Architektur 3.3): Nur hier werden die konkreten
Klassen erzeugt und zusammengesteckt.
"""

from __future__ import annotations

import os
import sys
from collections.abc import Sequence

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
    service = TaskService(JsonTaskRepository(default_data_path()), SystemClock())
    cli = CommandLineInterface(
        service,
        input,
        sys.stdout,
        sys.stderr,
        mailer_factory=lambda: SmtpMailer(MailSettings.from_env(os.environ)),  # CR-04
    )
    return cli.run(sys.argv[1:] if argv is None else argv)


if __name__ == "__main__":
    sys.exit(main())
