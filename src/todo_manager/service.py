"""Anwendungslogik des To-do-Managers (Komponente „TaskService“, Geschäftslogikschicht).

Der ``TaskService`` setzt die Use Cases um: Er lädt die Aufgaben, ändert sie über das
Domänenmodell und speichert sie sofort wieder (REQ-19). Repository und Uhr kennt er nur
über die Schnittstellen ``ITaskRepository`` und ``IClock`` (ADR-004). Deshalb importiert
dieses Modul weder ``repository.py`` noch ``clock.py`` (Detailentwurf 1.4).
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable
from datetime import date
from typing import Any, Protocol

from todo_manager.model import (
    Priority,
    SortKey,
    Status,
    Task,
    TaskCollection,
    TaskInfo,
    TaskOverview,
    Urgency,
)

# --- Schnittstellen (ADR-004) ---------------------------------------------------------


class ITaskRepository(Protocol):
    """Lädt und speichert alle Aufgaben (Muster „Repository“, Entwurf 4.1)."""

    def load(self) -> TaskCollection:
        """Liefert den gespeicherten Stand; eine leere Sammlung, wenn es noch keinen gibt."""

    def save(self, collection: TaskCollection) -> None:
        """Speichert den Stand alles-oder-nichts (NFR-02)."""


class IClock(Protocol):
    """Liefert das aktuelle Datum; im Test durch eine feste Uhr ersetzbar."""

    def today(self) -> date:
        """Gibt das heutige Datum zurück."""


class IMailer(Protocol):
    """Sendet eine E-Mail an den eingerichteten Empfänger (CR-04, ADR-008).

    Im Programm ``mail.SmtpMailer``, im Test eine Attrappe, die nichts wirklich sendet.
    """

    @property
    def recipient(self) -> str:
        """Adresse, an die die E-Mail geht."""

    def send(self, subject: str, body: str) -> None:
        """Sendet die E-Mail; wirft ``MailError``, wenn das nicht gelingt."""


# --- Text der Erinnerung (REQ-25, REQ-27) -------------------------------------------------


def describe_due_task(info: TaskInfo) -> str:
    """Eine fällige Aufgabe als Zeile, z. B. „Steuer abgeben – überfällig (Frist 05.12.2026)“."""
    due = info.task.due.strftime("%d.%m.%Y") if info.task.due is not None else "–"
    return f"{info.task.title} – {info.urgency.value} (Frist {due})"


def reminder_mail(overview: TaskOverview) -> tuple[str, str]:
    """Betreff und Text der Erinnerungs-E-Mail (REQ-27, AK-16.1).

    Enthält nur Titel, Art und Frist der fälligen Aufgaben, keine Beschreibung (NFR-05).
    """
    count = f"{overview.due} Aufgabe" if overview.due == 1 else f"{overview.due} Aufgaben"
    today = overview.today.strftime("%d.%m.%Y")
    subject = f"To-do-Manager: {count} fällig ({today})"
    lines = "\n".join(f"- {describe_due_task(info)}" for info in overview.due_tasks)
    body = (
        f"Hallo,\n\nam {today} brauchen dich diese Aufgaben:\n\n{lines}\n\n"
        "Diese E-Mail hat der To-do-Manager mit „todo erinnern --mail“ gesendet.\n"
    )
    return subject, body


# --- Sortierregeln (REQ-17; Strategy in funktionaler Form, Entwurf 4.3) ------------------


def _by_id(task: Task) -> tuple[Any, ...]:
    """Nach ID aufsteigend (REQ-14)."""
    return (task.id,)


def _by_due(task: Task) -> tuple[Any, ...]:
    """Frist aufsteigend, Aufgaben ohne Frist am Ende, bei Gleichstand nach ID."""
    return (task.due is None, task.due, task.id)


def _by_priority(task: Task) -> tuple[Any, ...]:
    """Hoch, mittel, niedrig, bei Gleichstand nach ID."""
    return (task.priority.rank(), task.id)


_SORT_KEYS: dict[SortKey | None, Callable[[Task], tuple[Any, ...]]] = {
    None: _by_id,
    SortKey.DUE: _by_due,
    SortKey.PRIORITY: _by_priority,
}


# --- TaskService ------------------------------------------------------------------------


class TaskService:
    """Setzt die Use Cases UC-01 bis UC-10 um.

    Jede Operation lädt den aktuellen Stand neu und hält keinen Zustand zwischen
    Aufrufen (sd Aufgabe löschen 2.3). Eine Änderung wird nur gespeichert, wenn sie
    vollständig gelungen ist; bei einer Ausnahme bleibt der gespeicherte Stand unverändert.

    Args:
        repository: Speicher für die Aufgaben.
        clock: Uhr für die Prüfung „überfällig“.
    """

    def __init__(self, repository: ITaskRepository, clock: IClock) -> None:
        self._repository = repository
        self._clock = clock

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        due: date | None = None,
    ) -> Task:
        """Legt eine neue Aufgabe mit Status „offen“ an und speichert sie (UC-01).

        Args:
            title: Titel; Leerzeichen am Rand werden entfernt (REQ-02).
            description: Optionale Beschreibung (REQ-06).
            priority: Priorität, standardmäßig „mittel“ (REQ-05).
            due: Optionale Frist (REQ-11).

        Returns:
            Die gespeicherte Aufgabe mit ihrer neuen ID (REQ-03, REQ-04).

        Raises:
            ValidationError: Wenn Titel oder Beschreibung ungültig sind; dann wird nichts
                gespeichert.
            StorageError: Wenn Laden oder Speichern scheitert.
        """
        collection = self._repository.load()
        task = Task(
            id=collection.issue_id(),
            title=title.strip(),
            description=description,
            priority=priority,
            due=due,
            status=Status.OPEN,
        )
        collection.add(task)
        self._repository.save(collection)
        return task

    def get_task(self, task_id: int) -> Task:
        """Liefert eine Aufgabe, z. B. um vor dem Löschen den Titel zu zeigen (REQ-09).

        Raises:
            TaskNotFoundError: Wenn es keine Aufgabe mit dieser ID gibt (REQ-08).
        """
        return self._repository.load().get(task_id)

    def get_task_info(self, task_id: int) -> TaskInfo:
        """Liefert eine Aufgabe mit der Angabe, ob sie überfällig ist (UC-09, REQ-21).

        Raises:
            TaskNotFoundError: Wenn es keine Aufgabe mit dieser ID gibt (REQ-08).
        """
        return self._info(self.get_task(task_id), self._clock.today())

    def update_task(
        self,
        task_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        priority: Priority | None = None,
        due: date | None = None,
        clear_due: bool = False,
    ) -> Task:
        """Ändert nur die übergebenen Felder einer Aufgabe und speichert sie (UC-02, REQ-07).

        Args:
            task_id: ID der Aufgabe.
            title: Neuer Titel oder ``None`` für unverändert; wird getrimmt (REQ-02).
            description: Neue Beschreibung oder ``None`` für unverändert (REQ-06).
            priority: Neue Priorität oder ``None`` für unverändert (REQ-10).
            due: Neue Frist oder ``None`` für unverändert (REQ-11).
            clear_due: ``True`` entfernt die Frist (REQ-11).

        Returns:
            Die geänderte Aufgabe.

        Raises:
            ValueError: Wenn ``due`` und ``clear_due`` zugleich angegeben sind. Das ist ein
                Programmierfehler; die CLI lässt nur eines von beiden zu.
            TaskNotFoundError: Wenn es keine Aufgabe mit dieser ID gibt (REQ-08).
            ValidationError: Wenn Titel oder Beschreibung ungültig sind; dann wird nichts
                gespeichert.
            StorageError: Wenn Laden oder Speichern scheitert.
        """
        if due is not None and clear_due:
            raise ValueError("due und clear_due schließen sich aus.")
        changes: dict[str, Any] = {}
        if title is not None:
            changes["title"] = title.strip()
        if description is not None:
            changes["description"] = description
        if priority is not None:
            changes["priority"] = priority
        if due is not None:
            changes["due"] = due
        if clear_due:
            changes["due"] = None
        return self._change(task_id, changes)

    def change_status(self, task_id: int, status: Status) -> Task:
        """Setzt den Status einer Aufgabe, egal welcher vorher galt (UC-04, REQ-13).

        Raises:
            TaskNotFoundError: Wenn es keine Aufgabe mit dieser ID gibt (REQ-08).
            StorageError: Wenn Laden oder Speichern scheitert.
        """
        return self._change(task_id, {"status": status})

    def delete_task(self, task_id: int) -> None:
        """Löscht eine Aufgabe und speichert sofort (UC-03, REQ-09, REQ-19).

        Die Bestätigung durch den Nutzer fragt vorher die Kommandozeile ab.

        Raises:
            TaskNotFoundError: Wenn es keine Aufgabe mit dieser ID gibt (REQ-08).
            StorageError: Wenn Laden oder Speichern scheitert.
        """
        collection = self._repository.load()
        collection.remove(task_id)
        self._repository.save(collection)

    def list_tasks(
        self,
        status: Status | None = None,
        priority: Priority | None = None,
        sort_by: SortKey | None = None,
    ) -> list[TaskInfo]:
        """Liefert die Aufgaben gefiltert und sortiert (UC-05, UC-07, UC-08).

        Args:
            status: Nur Aufgaben mit diesem Status, ``None`` = alle (REQ-16).
            priority: Nur Aufgaben mit dieser Priorität, ``None`` = alle (REQ-16).
            sort_by: Sortierkriterium; ``None`` = nach ID (REQ-14, REQ-17).

        Returns:
            Je Aufgabe ein ``TaskInfo`` mit der Angabe „überfällig“ (REQ-18). Beide Filter
            gelten zugleich (UND); sortiert wird nach dem Filtern (REQ-17).

        Raises:
            StorageError: Wenn das Laden scheitert.
        """
        tasks = [
            task
            for task in self._repository.load().all()
            if (status is None or task.status is status)
            and (priority is None or task.priority is priority)
        ]
        tasks.sort(key=_SORT_KEYS[sort_by])
        today = self._clock.today()
        return [self._info(task, today) for task in tasks]

    def get_overview(self) -> TaskOverview:
        """Liefert Kennzahlen über alle Aufgaben und die fälligen Aufgaben (CR-03).

        Die Zahlen gelten für alle gespeicherten Aufgaben, unabhängig von Filtern (REQ-24).
        Die fälligen Aufgaben sind die Grundlage für Hinweis und Benachrichtigung
        (REQ-25, REQ-26, UC-10).

        Raises:
            StorageError: Wenn das Laden scheitert.
        """
        today = self._clock.today()
        infos = [self._info(task, today) for task in self._repository.load().all()]
        counts = {urgency: 0 for urgency in Urgency}
        for info in infos:
            counts[info.urgency] += 1
        due_tasks = sorted(
            (info for info in infos if info.urgency.is_due),
            key=lambda info: (info.task.due, info.task.id),
        )
        return TaskOverview(
            today=today,
            total=len(infos),
            done=sum(1 for info in infos if info.task.status is Status.DONE),
            overdue=counts[Urgency.OVERDUE],
            due_today=counts[Urgency.DUE_TODAY],
            due_soon=counts[Urgency.DUE_SOON],
            due_tasks=tuple(due_tasks),
        )

    def send_reminder(self, mailer: IMailer) -> TaskOverview:
        """Sendet eine E-Mail mit allen fälligen Aufgaben, falls es welche gibt (UC-10, REQ-27).

        Args:
            mailer: Versand der E-Mail; wird nur aufgerufen, wenn etwas fällig ist (AK-16.2).

        Returns:
            Die Übersicht, damit die Oberfläche melden kann, ob gesendet wurde.

        Raises:
            StorageError: Wenn das Laden scheitert.
            MailError: Wenn das Senden scheitert (REQ-28).
        """
        overview = self.get_overview()
        if overview.due:
            mailer.send(*reminder_mail(overview))
        return overview

    # --- Hilfsoperationen ---------------------------------------------------------------

    def _change(self, task_id: int, changes: dict[str, Any]) -> Task:
        """Lädt eine Aufgabe, ändert Felder, prüft dabei die Invarianten und speichert."""
        collection = self._repository.load()
        task = dataclasses.replace(collection.get(task_id), **changes)
        collection.replace(task)
        self._repository.save(collection)
        return task

    @staticmethod
    def _info(task: Task, today: date) -> TaskInfo:
        """Verbindet eine Aufgabe mit ihren Angaben für heute (REQ-18, REQ-23)."""
        return TaskInfo.of(task, today)
