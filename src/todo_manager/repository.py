"""Speicherung der Aufgaben in einer JSON-Datei (Komponente „JsonTaskRepository“).

Format: ``docs/design/03-datenmodell.md``. Geschrieben wird atomar (ADR-002,
Sequenzdiagramm 2.4): erst eine temporäre Datei im selben Ordner, dann ``os.replace``.
Das Modul erfüllt ``ITaskRepository`` strukturell und importiert ``service.py`` nicht.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from datetime import date
from enum import Enum
from pathlib import Path
from typing import Any

from todo_manager.model import (
    Priority,
    Status,
    StorageError,
    Task,
    TaskCollection,
    ValidationError,
)

FORMAT_VERSION = 1
ENV_DATA_FILE = "TODO_MANAGER_FILE"

_TASK_FIELDS = {"id", "title", "description", "priority", "due", "status"}
_ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def default_data_path() -> Path:
    """Liefert den Pfad der Datendatei.

    Returns:
        Den Wert der Umgebungsvariable ``TODO_MANAGER_FILE``, falls gesetzt, sonst
        ``~/.todo-manager/tasks.json``. ``pathlib`` macht den Pfad plattformneutral (NFR-08).
    """
    configured = os.environ.get(ENV_DATA_FILE, "").strip()
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".todo-manager" / "tasks.json"


class _FormatError(Exception):
    """Interner Fehler: Der Dateiinhalt entspricht nicht dem Datenmodell."""


class JsonTaskRepository:
    """Lädt und speichert alle Aufgaben in einer JSON-Datei.

    Args:
        path: Pfad der Datendatei; Datei und Ordner müssen noch nicht existieren.
    """

    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> TaskCollection:
        """Liest alle Aufgaben aus der Datei, ohne sie zu verändern.

        Returns:
            Die gespeicherten Aufgaben oder eine leere Sammlung, wenn die Datei noch nicht
            existiert (REQ-20).

        Raises:
            StorageError: Wenn die Datei nicht lesbar ist oder nicht dem Datenmodell
                entspricht. Die Datei bleibt dann unverändert (NFR-02, NFR-04).
        """
        if not self._path.exists():
            return TaskCollection()
        try:
            text = self._path.read_text(encoding="utf-8")
        except OSError as error:
            raise StorageError(
                self._path,
                f"Datendatei {self._path} kann nicht gelesen werden "
                f"(Systemmeldung: {error.strerror or error}).",
            ) from error
        except UnicodeDecodeError as error:
            raise self._broken("kein gültiger UTF-8-Text") from error
        try:
            return self._collection_from_json(text)
        except _FormatError as error:
            raise self._broken(str(error)) from error
        except ValueError as error:  # aus TaskCollection: doppelte ID oder next_id zu klein
            raise self._broken(str(error).rstrip(".")) from error

    def _broken(self, detail: str) -> StorageError:
        """Erzeugt die Meldung für eine Datei, die nicht dem Datenmodell entspricht."""
        return StorageError(
            self._path,
            f"Datendatei {self._path} ist beschädigt und wurde nicht verändert ({detail}).",
        )

    def save(self, collection: TaskCollection) -> None:
        """Speichert alle Aufgaben atomar: danach gilt der neue oder der alte Stand, nie halb.

        Args:
            collection: Die vollständige Sammlung, die gespeichert werden soll (REQ-19).

        Raises:
            StorageError: Wenn nicht geschrieben werden kann; die bisherige Datei bleibt
                dann unverändert (NFR-02).
        """
        content = {
            "version": FORMAT_VERSION,
            "next_id": collection.next_id(),
            "tasks": [self._task_to_dict(task) for task in collection.all()],
        }
        temp_name: str | None = None
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            # Temporäre Datei im selben Ordner: os.replace ist nur innerhalb eines
            # Dateisystems atomar (ADR-002).
            handle, temp_name = tempfile.mkstemp(
                dir=self._path.parent, prefix=f".{self._path.name}.", suffix=".tmp"
            )
            with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as file:
                json.dump(content, file, ensure_ascii=False, indent=2)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp_name, self._path)
        except OSError as error:
            if temp_name is not None:
                Path(temp_name).unlink(missing_ok=True)
            raise StorageError(
                self._path,
                f"Datendatei {self._path} konnte nicht gespeichert werden; der bisherige "
                f"Stand ist unverändert (Systemmeldung: {error.strerror or error}).",
            ) from error

    # --- Umwandlung Datei <-> Objekte -------------------------------------------

    def _collection_from_json(self, text: str) -> TaskCollection:
        """Prüft den Dateiinhalt gegen das Schema (Datenmodell 3.2) und baut die Sammlung."""
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            raise _FormatError(
                f"kein gültiges JSON in Zeile {error.lineno}, Spalte {error.colno}"
            ) from error
        if not isinstance(data, dict):
            raise _FormatError("oberste Ebene ist kein Objekt")
        version = _require(data, "version", int)
        if version != FORMAT_VERSION:
            raise _FormatError(f"Datenformat Version {version} wird nicht unterstützt")
        next_id = _require(data, "next_id", int)
        tasks = _require(data, "tasks", list)
        # Der Konstruktor von TaskCollection prüft eindeutige IDs und next_id (ValueError)
        return TaskCollection([self._task_from_dict(item) for item in tasks], next_id)

    @staticmethod
    def _task_to_dict(task: Task) -> dict[str, Any]:
        """Wandelt eine Aufgabe in ein JSON-Objekt nach Datenmodell 3.2 um."""
        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "priority": task.priority.value,
            "due": task.due.isoformat() if task.due is not None else None,
            "status": task.status.value,
        }

    @staticmethod
    def _task_from_dict(data: Any) -> Task:
        """Baut eine Aufgabe aus einem JSON-Objekt.

        Titel und Beschreibung prüft der Konstruktor von ``Task`` (Invarianten, DRY).
        """
        if not isinstance(data, dict):
            raise _FormatError("Eintrag in „tasks“ ist kein Objekt")
        if set(data) != _TASK_FIELDS:
            raise _FormatError(
                f"Aufgabe hat die Felder {sorted(data)}, erwartet {sorted(_TASK_FIELDS)}"
            )
        task_id = _require(data, "id", int)
        try:
            return Task(
                id=task_id,
                title=_require(data, "title", str),
                description=_require(data, "description", str),
                priority=_enum_value(Priority, data, "priority"),
                due=_due_date(data["due"]),
                status=_enum_value(Status, data, "status"),
            )
        except (_FormatError, ValidationError) as error:
            detail = error.message if isinstance(error, ValidationError) else str(error)
            raise _FormatError(f"Aufgabe {task_id}: {detail.rstrip('.')}") from error


def _require(data: dict[str, Any], key: str, expected: type) -> Any:
    """Liefert ``data[key]`` und prüft den JSON-Typ; ``bool`` gilt nicht als Zahl."""
    if key not in data:
        raise _FormatError(f"Feld „{key}“ fehlt")
    value = data[key]
    if not isinstance(value, expected) or (expected is int and isinstance(value, bool)):
        raise _FormatError(f"Feld „{key}“ hat den falschen Typ")
    return value


def _enum_value(enum_class: type[Enum], data: dict[str, Any], key: str) -> Any:
    """Liest Priorität oder Status in genau der gespeicherten Schreibweise (Datenmodell 3.2).

    Anders als ``from_text`` wird die Groß-/Kleinschreibung hier nicht ausgeglichen: Die
    Datei enthält immer die Schreibweise aus dem Glossar.
    """
    value = _require(data, key, str)
    for member in enum_class:
        if member.value == value:
            return member
    allowed = ", ".join(member.value for member in enum_class)
    raise _FormatError(f"Wert „{value}“ im Feld „{key}“ ist nicht erlaubt (erlaubt: {allowed})")


def _due_date(value: Any) -> date | None:
    """Liest eine Frist im Format JJJJ-MM-TT oder ``null`` (Datenmodell 3.2)."""
    if value is None:
        return None
    if not isinstance(value, str) or not _ISO_DATE.fullmatch(value):
        raise _FormatError(f"Frist „{value}“ hat nicht das Format JJJJ-MM-TT")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise _FormatError(f"Frist „{value}“ ist kein gültiges Datum") from None
