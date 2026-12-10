"""Kommandozeile des To-do-Managers (Komponente „CLI“, Präsentationsschicht).

Liest Befehle mit ``argparse`` ein (ADR-003), wandelt Texte in Datentypen um, fragt die
Löschbestätigung ab und gibt Tabellen und Meldungen aus. Geschäftsregeln und Dateizugriff
liegen nicht hier, sondern im ``TaskService`` (Architektur 3.1).
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Callable, Sequence
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, datetime
from typing import TextIO

from todo_manager.model import (
    MAX_DESCRIPTION_LENGTH,
    MAX_TITLE_LENGTH,
    MailError,
    Priority,
    SortKey,
    Status,
    TaskInfo,
    TaskOverview,
    TodoError,
    ValidationError,
)
from todo_manager.service import IMailer, TaskService, describe_due_task

DATE_FORMAT = "%d.%m.%Y"
DATE_EXAMPLE = "31.07.2027"
OVERDUE_MARK = "ÜBERFÄLLIG"
MISSING = "–"

_DATE_PATTERN = re.compile(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}")

_EXAMPLES = f"""\
Beispiele:
  todo neu "Steuer abgeben" -p hoch -f {DATE_EXAMPLE}
  todo liste --status offen --sortieren frist
  todo status 1 erledigt
  todo bearbeiten 1 --keine-frist
  todo zeigen 1
  todo loeschen 1
  todo erinnern --mail

Hilfe zu einem Befehl: todo BEFEHL -h, z. B. todo neu -h"""


def _values(enum_class: type[Priority] | type[Status] | type[SortKey]) -> str:
    """Erlaubte Werte einer Aufzählung für Hilfetexte, z. B. „hoch, mittel, niedrig“."""
    return ", ".join(member.value for member in enum_class)


def _parse_id(text: str) -> int:
    """Wandelt die ID-Eingabe in eine Zahl um; bei Fehlern mit deutscher Meldung (NFR-04)."""
    try:
        return int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"ungültige ID „{text}“. Erwartet wird eine ganze Zahl, z. B. 3."
        ) from None


class _GermanHelpFormatter(argparse.RawDescriptionHelpFormatter):
    """Hilfe mit „Aufruf:“ statt „usage:“; Beispiele behalten ihre Zeilenumbrüche."""

    def add_usage(self, usage, actions, groups, prefix=None):
        """Setzt „Aufruf: “ als Präfix der Aufrufzeile."""
        super().add_usage(usage, actions, groups, "Aufruf: " if prefix is None else prefix)


class _Parser(argparse.ArgumentParser):
    """``ArgumentParser`` mit deutschen Überschriften, Hilfeoption und Fehlerpräfix.

    Die eigentlichen Fehlertexte von ``argparse`` bleiben englisch (ADR-003, Konsequenzen).
    """

    def __init__(self, *args, **kwargs) -> None:
        kwargs.setdefault("formatter_class", _GermanHelpFormatter)
        kwargs["add_help"] = False
        super().__init__(*args, **kwargs)
        # argparse bietet für die Überschriften keine öffentliche Einstellung
        self._positionals.title = "Argumente"
        self._optionals.title = "Optionen"
        self.add_argument("-h", "--help", action="help", help="diese Hilfe anzeigen")

    def error(self, message: str):
        """Gibt Aufrufzeile und Fehler auf stderr aus und beendet mit Exit-Code 2."""
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: Fehler: {message}\n")


class CommandLineInterface:
    """Nimmt Befehle entgegen und gibt die Ergebnisse als Text aus (UC-01 bis UC-10).

    Args:
        service: Anwendungslogik, an die alle Use Cases weitergegeben werden.
        input_func: Liest eine Eingabezeile, z. B. ``input``; für die Löschbestätigung.
        out: Ziel für normale Ausgaben, z. B. ``sys.stdout``.
        err: Ziel für Fehlermeldungen, z. B. ``sys.stderr``.
        mailer_factory: Erzeugt den Mailversand erst bei ``erinnern --mail`` (CR-04). So
            stören fehlende Mail-Einstellungen keinen anderen Befehl.
    """

    def __init__(
        self,
        service: TaskService,
        input_func: Callable[[str], str],
        out: TextIO,
        err: TextIO,
        mailer_factory: Callable[[], IMailer] | None = None,
    ) -> None:
        self._service = service
        self._mailer_factory = mailer_factory
        self._input = input_func
        self._out = out
        self._err = err

    def run(self, argv: Sequence[str]) -> int:
        """Führt einen Befehl aus.

        Args:
            argv: Argumente ohne Programmnamen, z. B. ``["neu", "Einkaufen"]``.

        Returns:
            Exit-Code: 0 = Erfolg, 1 = fachlicher Fehler, 2 = falsche Befehlssyntax.
        """
        parser = self._build_parser()
        try:
            # argparse schreibt Hilfe und Syntaxfehler selbst; umgeleitet in out/err
            with redirect_stdout(self._out), redirect_stderr(self._err):
                args = parser.parse_args(list(argv))
        except SystemExit as exit_:
            return exit_.code if isinstance(exit_.code, int) else 0
        try:
            args.handler(args)
        except TodoError as error:
            self._print_error(error.message)
            return 1
        return 0

    # --- Parser -----------------------------------------------------------------------

    def _build_parser(self) -> argparse.ArgumentParser:
        """Baut den Parser mit allen Unterbefehlen (Detailentwurf 1.3, Befehle)."""
        parser = _Parser(
            prog="todo",
            description="To-do-Manager: Aufgaben mit Prioritäten, Fristen und Status verwalten.",
            epilog=_EXAMPLES,
        )
        commands = parser.add_subparsers(title="Befehle", metavar="BEFEHL", required=True)

        new = commands.add_parser(
            "neu",
            help="neue Aufgabe anlegen",
            description="Legt eine neue Aufgabe mit Status „offen“ an.",
            epilog=f'Beispiel: todo neu "Steuer abgeben" -p hoch -f {DATE_EXAMPLE}',
        )
        new.add_argument(
            "title",
            metavar="TITEL",
            help=f"Titel, 1 bis {MAX_TITLE_LENGTH} Zeichen; mit Leerzeichen in Anführungszeichen",
        )
        self._add_field_options(new)
        new.set_defaults(handler=self._cmd_new)

        edit = commands.add_parser(
            "bearbeiten",
            help="Titel, Beschreibung, Priorität oder Frist ändern",
            description="Ändert nur die angegebenen Felder einer Aufgabe.",
            epilog=f"Beispiel: todo bearbeiten 3 -p niedrig -f {DATE_EXAMPLE}",
        )
        edit.add_argument("task_id", metavar="ID", type=_parse_id, help="ID der Aufgabe")
        edit.add_argument("-t", "--titel", dest="title", metavar="TITEL", help="neuer Titel")
        self._add_field_options(edit, allow_clear_due=True)
        edit.set_defaults(handler=self._cmd_edit)

        delete = commands.add_parser(
            "loeschen",
            help="Aufgabe nach Rückfrage löschen",
            description="Löscht eine Aufgabe. Gelöscht wird nur nach Bestätigung mit „j“.",
            epilog="Beispiel: todo loeschen 3",
        )
        delete.add_argument("task_id", metavar="ID", type=_parse_id, help="ID der Aufgabe")
        delete.set_defaults(handler=self._cmd_delete)

        status = commands.add_parser(
            "status",
            help="Status einer Aufgabe setzen",
            description="Setzt den Status einer Aufgabe, egal welcher vorher galt.",
            epilog="Beispiele: todo status 3 erledigt, todo status 3 in Bearbeitung",
        )
        status.add_argument("task_id", metavar="ID", type=_parse_id, help="ID der Aufgabe")
        status.add_argument(
            "status", metavar="STATUS", nargs="+", help=f"neuer Status: {_values(Status)}"
        )
        status.set_defaults(handler=self._cmd_status)

        listing = commands.add_parser(
            "liste",
            help="Aufgaben als Tabelle anzeigen, auch gefiltert und sortiert",
            description="Zeigt die Aufgaben als Tabelle. Filter gelten zusammen (UND).",
            epilog="Beispiel: todo liste --status offen --prioritaet hoch --sortieren frist",
        )
        listing.add_argument(
            "--status", metavar="STATUS", help=f"nur Aufgaben mit diesem Status: {_values(Status)}"
        )
        listing.add_argument(
            "-p",
            "--prioritaet",
            dest="priority",
            metavar="PRIORITÄT",
            help=f"nur Aufgaben mit dieser Priorität: {_values(Priority)}",
        )
        listing.add_argument(
            "--sortieren",
            dest="sort_by",
            choices=[key.value for key in SortKey],
            help="sortieren nach Frist (ohne Frist am Ende) oder Priorität (hoch zuerst)",
        )
        listing.set_defaults(handler=self._cmd_list)

        show = commands.add_parser(
            "zeigen",
            help="eine Aufgabe mit allen Feldern anzeigen",
            description="Zeigt eine Aufgabe mit allen Feldern, auch der Beschreibung.",
            epilog="Beispiel: todo zeigen 3",
        )
        show.add_argument("task_id", metavar="ID", type=_parse_id, help="ID der Aufgabe")
        show.set_defaults(handler=self._cmd_show)

        remind = commands.add_parser(
            "erinnern",
            help="fällige Aufgaben anzeigen oder per E-Mail senden",
            description=(
                "Zeigt die überfälligen und heute fälligen Aufgaben. Mit --mail wird eine "
                "E-Mail an die eingerichtete Adresse gesendet, aber nur, wenn etwas fällig ist. "
                "Einrichtung: README, Abschnitt „Erinnerung per E-Mail“."
            ),
            epilog="Beispiel: todo erinnern --mail",
        )
        remind.add_argument(
            "--mail", action="store_true", help="Erinnerung per E-Mail senden (CR-04)"
        )
        remind.set_defaults(handler=self._cmd_remind)
        return parser

    @staticmethod
    def _add_field_options(parser: argparse.ArgumentParser, allow_clear_due: bool = False) -> None:
        """Optionen für Beschreibung, Priorität und Frist (gemeinsam für neu und bearbeiten)."""
        parser.add_argument(
            "-b",
            "--beschreibung",
            dest="description",
            metavar="TEXT",
            help=f"Beschreibung, höchstens {MAX_DESCRIPTION_LENGTH} Zeichen",
        )
        parser.add_argument(
            "-p",
            "--prioritaet",
            dest="priority",
            metavar="PRIORITÄT",
            help=f"{_values(Priority)}" + ("" if allow_clear_due else " (Standard: mittel)"),
        )
        due = parser.add_mutually_exclusive_group() if allow_clear_due else parser
        due.add_argument(
            "-f", "--frist", dest="due", metavar="TT.MM.JJJJ", help=f"Frist, z. B. {DATE_EXAMPLE}"
        )
        if allow_clear_due:
            due.add_argument(
                "--keine-frist", dest="clear_due", action="store_true", help="Frist entfernen"
            )

    # --- Befehle ------------------------------------------------------------------------

    def _cmd_new(self, args: argparse.Namespace) -> None:
        """UC-01: Aufgabe anlegen und ihre ID ausgeben (REQ-04)."""
        task = self._service.create_task(
            args.title,
            args.description if args.description is not None else "",
            Priority.from_text(args.priority) if args.priority is not None else Priority.MEDIUM,
            self._parse_date(args.due) if args.due is not None else None,
        )
        self._print(f"Aufgabe {task.id} angelegt.")

    def _cmd_edit(self, args: argparse.Namespace) -> None:
        """UC-02: nur die angegebenen Felder ändern (REQ-07)."""
        if (
            all(value is None for value in (args.title, args.description, args.priority, args.due))
            and not args.clear_due
        ):
            raise ValidationError(
                "Keine Änderung angegeben. Beispiel: todo bearbeiten "
                f'{args.task_id} -t "Neuer Titel" (alle Optionen: todo bearbeiten -h)'
            )
        task = self._service.update_task(
            args.task_id,
            title=args.title,
            description=args.description,
            priority=Priority.from_text(args.priority) if args.priority is not None else None,
            due=self._parse_date(args.due) if args.due is not None else None,
            clear_due=args.clear_due,
        )
        self._print(f"Aufgabe {task.id} geändert.")

    def _cmd_delete(self, args: argparse.Namespace) -> None:
        """UC-03: Titel zeigen, Bestätigung abfragen, nur bei „j“ löschen (REQ-09)."""
        task = self._service.get_task(args.task_id)
        try:
            answer = self._input(f"Aufgabe {task.id} „{task.title}“ wirklich löschen? (j/n) ")
        except EOFError:
            answer = ""
        # Windows PowerShell setzt beim Weiterleiten („"j" | todo loeschen 3“) ein BOM davor
        if answer.strip().lstrip("﻿") != "j":
            self._print("Löschen abgebrochen.")
            return
        self._service.delete_task(task.id)
        self._print(f"Aufgabe {task.id} gelöscht.")

    def _cmd_status(self, args: argparse.Namespace) -> None:
        """UC-04: Status setzen; „in Bearbeitung“ geht mit oder ohne Anführungszeichen."""
        task = self._service.change_status(args.task_id, Status.from_text(" ".join(args.status)))
        self._print(f"Status von Aufgabe {task.id}: {task.status.value}.")

    def _cmd_list(self, args: argparse.Namespace) -> None:
        """UC-05, UC-07, UC-08, UC-10: Erinnerung und Tabelle, gefiltert und sortiert."""
        status = Status.from_text(args.status) if args.status is not None else None
        priority = Priority.from_text(args.priority) if args.priority is not None else None
        sort_by = SortKey(args.sort_by) if args.sort_by is not None else None
        items = self._service.list_tasks(status, priority, sort_by)
        overview = self._service.get_overview()
        if overview.due:
            # REQ-25, AK-15.3: Erinnerung vor der Tabelle, unabhängig vom Filter
            self._print(self._reminder_line(overview))
        if items:
            self._print(self._format_table(items))
        elif status is None and priority is None:
            self._print("Keine Aufgaben vorhanden.")
        else:
            self._print("Keine Aufgaben passend zum Filter.")

    def _cmd_remind(self, args: argparse.Namespace) -> None:
        """UC-10: fällige Aufgaben anzeigen oder per E-Mail senden (REQ-27, REQ-28)."""
        if not args.mail:
            overview = self._service.get_overview()
            if not overview.due:
                self._print("Keine fälligen Aufgaben.")
                return
            self._print(self._reminder_line(overview))
            for info in overview.due_tasks:
                self._print(f"  {info.task.id}: {describe_due_task(info)}")
            return
        if self._mailer_factory is None:
            raise MailError("Der Mailversand ist in diesem Programm nicht eingerichtet.")
        mailer = self._mailer_factory()  # wirft MailError bei fehlenden Einstellungen
        overview = self._service.send_reminder(mailer)
        if overview.due:
            self._print(
                f"Erinnerung per E-Mail an {mailer.recipient} gesendet ({overview.due} fällig)."
            )
        else:
            self._print("Keine fälligen Aufgaben. Es wurde keine E-Mail gesendet.")

    @staticmethod
    def _reminder_line(overview: TaskOverview) -> str:
        """Erinnerungszeile, z. B. „Erinnerung: 1 Aufgabe ist fällig (…)“ (REQ-25)."""
        verb = "Aufgabe ist" if overview.due == 1 else "Aufgaben sind"
        return (
            f"Erinnerung: {overview.due} {verb} fällig "
            f"({overview.overdue} überfällig, {overview.due_today} heute fällig)."
        )

    def _cmd_show(self, args: argparse.Namespace) -> None:
        """UC-09: eine Aufgabe mit allen Feldern anzeigen (REQ-21)."""
        self._print(self._format_details(self._service.get_task_info(args.task_id)))

    # --- Umwandeln und Formatieren --------------------------------------------------------

    @staticmethod
    def _parse_date(text: str) -> date:
        """Wandelt eine Frist im Format TT.MM.JJJJ in ein Datum um (REQ-11, REQ-12).

        Raises:
            ValidationError: Wenn der Text nicht das Format hat oder kein gültiges
                Kalenderdatum ist (z. B. 31.02.2026); die Meldung zeigt ein Beispiel.
        """
        if _DATE_PATTERN.fullmatch(text.strip()):
            try:
                return datetime.strptime(text.strip(), DATE_FORMAT).date()
            except ValueError:
                pass
        raise ValidationError(
            f"Ungültige Frist „{text}“. Erwartet wird ein gültiges Datum im Format "
            f"TT.MM.JJJJ, z. B. {DATE_EXAMPLE}."
        )

    @staticmethod
    def _format_due(info: TaskInfo) -> str:
        """Frist als TT.MM.JJJJ, bei überfälligen Aufgaben mit „ÜBERFÄLLIG“ (REQ-18)."""
        if info.task.due is None:
            return MISSING
        text = info.task.due.strftime(DATE_FORMAT)
        return f"{text} {OVERDUE_MARK}" if info.is_overdue else text

    @classmethod
    def _format_table(cls, items: list[TaskInfo]) -> str:
        """Tabelle mit den Spalten ID, Titel, Priorität, Frist, Status (REQ-14)."""
        header = ["ID", "Titel", "Priorität", "Frist", "Status"]
        rows = [
            [
                str(info.task.id),
                info.task.title,
                info.task.priority.value,
                cls._format_due(info),
                info.task.status.value,
            ]
            for info in items
        ]
        widths = [max(len(row[i]) for row in [header, *rows]) for i in range(len(header))]

        def line(cells: list[str]) -> str:
            first = cells[0].rjust(widths[0])
            rest = [cell.ljust(width) for cell, width in zip(cells[1:], widths[1:], strict=True)]
            return " | ".join([first, *rest]).rstrip()

        separator = "-+-".join("-" * width for width in widths)
        return "\n".join([line(header), separator, *(line(row) for row in rows)])

    @classmethod
    def _format_details(cls, info: TaskInfo) -> str:
        """Eine Zeile je Feld, fehlende Werte als „–“ (REQ-21)."""
        task = info.task
        fields = [
            ("ID", str(task.id)),
            ("Titel", task.title),
            ("Beschreibung", task.description or MISSING),
            ("Priorität", task.priority.value),
            ("Frist", cls._format_due(info)),
            ("Status", task.status.value),
        ]
        return "\n".join(f"{label + ':':<14}{value}" for label, value in fields)

    # --- Ausgabe --------------------------------------------------------------------------

    def _print(self, text: str) -> None:
        """Schreibt eine normale Ausgabe."""
        print(text, file=self._out)

    def _print_error(self, text: str) -> None:
        """Schreibt eine Fehlermeldung."""
        print(text, file=self._err)
