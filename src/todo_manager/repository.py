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
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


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
                self._path, f"Datendatei {self._path} kann nicht gelesen werden ({error})."
            ) from error
        except UnicodeDecodeError as error:
            raise StorageError(
                self._path,
                f"Datendatei {self._path} ist beschädigt und wurde nicht verändert "
                f"(kein gültiger UTF-8-Text).",
            ) from error
        try:
            return self._collection_from_json(text)
        except (_FormatError, ValidationError, ValueError) as error:
            detail = error.message if isinstance(error, ValidationError) else str(error)
            raise StorageError(
                self._path,
                f"Datendatei {self._path} ist beschädigt und wurde nicht verändert ({detail}).",
            ) from error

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
                f"Datendatei {self._path} konnte nicht gespeichert werden; "
                f"der bisherige Stand ist unverändert ({error}).",
            ) from error

    # --- Umwandlung Datei <-> Objekte -------------------------------------------

    def _collection_from_json(self, text: str) -> TaskCollection:
        """Prüft den Dateiinhalt gegen das Schema (Datenmodell 3.2) und baut die Sammlung."""
        try:
            data = json.loads(text)
        except json.JSONDecodeError as error:
            raise _FormatError(f"kein gültiges JSON: {error.msg}, Zeile {error.lineno}") from error
        if not isinstance(data, dict):
            raise _FormatError("oberste Ebene ist kein Objekt")
        version = data.get("version")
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
        due_text = data["due"]
        if due_text is not None and not (
            isinstance(due_text, str) and _ISO_DATE.fullmatch(due_text)
        ):
            raise _FormatError(f"Frist „{due_text}“ ist kein Datum JJJJ-MM-TT")
        try:
            priority = Priority(_require(data, "priority", str))
            status = Status(_require(data, "status", str))
        except ValueError as error:
            raise _FormatError(str(error)) from error
        return Task(
            id=_require(data, "id", int),
            title=_require(data, "title", str),
            description=_require(data, "description", str),
            priority=priority,
            due=date.fromisoformat(due_text) if due_text is not None else None,
            status=status,
        )


def _require(data: dict[str, Any], key: str, expected: type) -> Any:
    """Liefert ``data[key]`` und prüft den JSON-Typ; ``bool`` gilt nicht als Zahl."""
    if key not in data:
        raise _FormatError(f"Feld „{key}“ fehlt")
    value = data[key]
    if not isinstance(value, expected) or (expected is int and isinstance(value, bool)):
        raise _FormatError(f"Feld „{key}“ hat den falschen Typ")
    return value
