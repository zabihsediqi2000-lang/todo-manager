"""Domänenmodell des To-do-Managers (Komponente „Domain“, Geschäftslogikschicht).

Enthält die fachlichen Begriffe aus dem Glossar: Aufgabe, Priorität, Status und die
Sammlung aller Aufgaben, dazu die fachlichen Ausnahmen. Das Modul importiert kein
anderes Projektmodul (Detailentwurf 1.4).

Warum hier? Alle Regeln über eine Aufgabe (z. B. „Titel 1 bis 100 Zeichen“, „überfällig“)
stehen an genau einer Stelle. Kommandozeile und Weboberfläche benutzen dieselben Regeln
und zeigen deshalb dieselben Meldungen (DRY, docs/design/04-entwurfsprinzipien-und-muster.md).

Aufbau dieser Datei:
    1. Ausnahmen          fachliche Fehler mit deutscher Meldung (NFR-04)
    2. Datum              Ein- und Ausgabe als TT.MM.JJJJ (REQ-11, #62)
    3. Aufzählungen       Priorität, Status, Sortierung, Dringlichkeit
    4. Aufgabe            ``Task`` mit Prüfregeln, ``TaskInfo``, ``TaskOverview``
    5. Sammlung           ``TaskCollection`` mit ID-Vergabe (REQ-03)

Entstanden am 08.12.2026 (#15, v0.3), erweitert durch CR-01, CR-03, CR-04 und #74.
"""

# Typangaben wie „int | None“ werden erst bei Bedarf ausgewertet (übliche Python-Praxis)
from __future__ import annotations

# Nur Standardbibliothek: re = Muster für das Datum, dataclass = Klassen mit Feldern,
# date/datetime = Datum, Enum = feste Auswahl von Werten, Path = Dateipfad (für StorageError).
# Das Modell importiert kein anderes Projektmodul: Es ist die unterste Schicht.
import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from pathlib import Path

# Glossar „Titel“ / „Beschreibung“; auch für Hilfetexte verwendet (DRY)
MAX_TITLE_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 500
# Glossar „Bald fällig“: Frist 1 bis 3 Tage nach dem aktuellen Datum (CR-03)
DUE_SOON_DAYS = 3
# Glossar „Frist“: Ein- und Ausgabe als TT.MM.JJJJ in beiden Oberflächen (REQ-11, REQ-12)
DATE_FORMAT = "%d.%m.%Y"
DATE_EXAMPLE = "31.07.2027"
# Nur ASCII-Ziffern: \d würde auch arabische oder hochgestellte Ziffern annehmen (#74)
_GERMAN_DATE = re.compile(r"[0-9]{2}\.[0-9]{2}\.[0-9]{4}")


# --- Ausnahmen (Detailentwurf 1.2) -------------------------------------------


class TodoError(Exception):
    """Oberklasse aller fachlichen Fehler; die CLI fängt sie an einer Stelle ab.

    Attributes:
        message: Deutsche Meldung für den Nutzer.
    """

    def __init__(self, message: str) -> None:
        super().__init__(message)
        # Eigenes Attribut, damit CLI und Web die Meldung ohne str(error) ausgeben können
        self.message = message


class ValidationError(TodoError):
    """Eine Eingabe oder ein gespeicherter Wert verletzt eine fachliche Regel."""


class TaskNotFoundError(TodoError):
    """Es gibt keine Aufgabe mit der angegebenen ID (REQ-08).

    Attributes:
        task_id: Die gesuchte, nicht vorhandene ID.
    """

    def __init__(self, task_id: int) -> None:
        super().__init__(f"Aufgabe mit ID {task_id} nicht gefunden.")
        # ID merken, damit Tests und Oberflächen sie auslesen können
        self.task_id = task_id


class StorageError(TodoError):
    """Die Datendatei kann nicht gelesen oder geschrieben werden (NFR-02).

    Attributes:
        path: Pfad der betroffenen Datendatei.
    """

    def __init__(self, path: Path, message: str) -> None:
        super().__init__(message)
        # Pfad merken, damit die Meldung sagt, welche Datei betroffen ist
        self.path = path


class MailError(TodoError):
    """Die Erinnerungs-E-Mail kann nicht gesendet werden (CR-04, REQ-28).

    Die Meldung nennt die Ursache, z. B. fehlende Umgebungsvariablen, aber nie das Passwort.
    """


# --- Datum (Glossar „Frist“) ------------------------------------------------------


def format_date(value: date) -> str:
    """Datum als TT.MM.JJJJ, z. B. „05.12.2026“ (REQ-11)."""
    # strftime wandelt das Datum mit dem Muster %d.%m.%Y in Text um
    return value.strftime(DATE_FORMAT)


def parse_date(text: str) -> date:
    """Wandelt eine Eingabe im Format TT.MM.JJJJ in ein Datum um (REQ-11, REQ-12).

    Gemeinsam für Kommandozeile und Weboberfläche, damit beide dieselben Eingaben annehmen
    und dieselbe Meldung zeigen.

    Args:
        text: Eingabe des Nutzers; Leerzeichen am Rand sind erlaubt.

    Raises:
        ValidationError: Wenn der Text nicht das Format hat oder kein gültiges
            Kalenderdatum ist (z. B. 31.02.2026); die Meldung zeigt ein Beispiel.
    """
    # Zwei Schritte: Das Muster erzwingt genau TT.MM.JJJJ (strptime allein nähme auch
    # „1.2.2026“). strptime prüft danach, ob es den Tag wirklich gibt (31.02. → Fehler).
    if _GERMAN_DATE.fullmatch(text.strip()):
        try:
            return datetime.strptime(text.strip(), DATE_FORMAT).date()
        except ValueError:
            pass  # gleiche Meldung wie bei falschem Format, siehe unten
    # Die Meldung nennt Eingabe, erwartetes Format und ein Beispiel (NFR-04)
    raise ValidationError(
        f"Ungültige Frist „{text}“. Erwartet wird ein gültiges Datum im Format "
        f"TT.MM.JJJJ, z. B. {DATE_EXAMPLE}."
    )


# --- Aufzählungen ---------------------------------------------------------------


def _allowed_values(enum_class: type[Enum]) -> str:
    """Liefert die erlaubten Werte einer Aufzählung für Fehlermeldungen."""
    return ", ".join(member.value for member in enum_class)


def _lookup(enum_class: type[Enum], text: str) -> Enum | None:
    """Sucht ein Element anhand seines Textes ohne Beachtung der Groß-/Kleinschreibung."""
    # casefold statt lower: vergleicht auch Sonderfälle wie „ß“ richtig (REQ-10, REQ-13)
    wanted = text.strip().casefold()
    for member in enum_class:
        # Jeden erlaubten Wert vergleichen; der erste Treffer gewinnt
        if member.value.casefold() == wanted:
            return member
    return None


class Priority(Enum):
    """Priorität einer Aufgabe (REQ-10). Der Wert ist die Schreibweise aus dem Glossar."""

    # Reihenfolge = Rangfolge beim Sortieren; der Text ist die Schreibweise im Glossar
    HIGH = "hoch"
    MEDIUM = "mittel"
    LOW = "niedrig"

    def rank(self) -> int:
        """Liefert die Rangfolge für die Sortierung: hoch = 0, mittel = 1, niedrig = 2 (REQ-17)."""
        # Die Reihenfolge der Definition oben ist die Rangfolge; so gibt es keine zweite Liste
        return list(Priority).index(self)

    @classmethod
    def from_text(cls, text: str) -> Priority:
        """Wandelt eine Eingabe wie „HOCH“ in eine Priorität um (Glossar „Erlaubter Wert“).

        Args:
            text: Eingabe des Nutzers; Groß-/Kleinschreibung ist egal.

        Returns:
            Die passende Priorität.

        Raises:
            ValidationError: Wenn der Text keiner erlaubten Priorität entspricht.
        """
        member = _lookup(cls, text)
        if member is None:
            raise ValidationError(f"Ungültige Priorität „{text}“. Erlaubt: {_allowed_values(cls)}.")
        return member


class Status(Enum):
    """Bearbeitungsstand einer Aufgabe (REQ-13). Der Wert ist die Schreibweise aus dem Glossar."""

    # Die drei Zustände aus dem Zustandsdiagramm (Entwurf 2.5); jeder Wechsel ist erlaubt
    OPEN = "offen"
    IN_PROGRESS = "in Bearbeitung"
    DONE = "erledigt"

    @classmethod
    def from_text(cls, text: str) -> Status:
        """Wandelt eine Eingabe wie „Erledigt“ in einen Status um (Glossar „Erlaubter Wert“).

        Args:
            text: Eingabe des Nutzers; Groß-/Kleinschreibung ist egal.

        Returns:
            Der passende Status.

        Raises:
            ValidationError: Wenn der Text keinem erlaubten Status entspricht.
        """
        member = _lookup(cls, text)
        if member is None:
            raise ValidationError(f"Ungültiger Status „{text}“. Erlaubt: {_allowed_values(cls)}.")
        return member


class SortKey(Enum):
    """Sortierkriterium der Aufgabenliste (REQ-17); der Wert ist der Text in der CLI."""

    # Der Text ist das, was hinter --sortieren eingegeben wird
    DUE = "frist"
    PRIORITY = "prioritaet"


class Urgency(Enum):
    """Dringlichkeit einer Aufgabe an einem Tag (Glossar, CR-03, REQ-23).

    Die Reihenfolge der Elemente ist die Rangfolge: am dringendsten zuerst.
    """

    # Vom dringendsten zum harmlosesten
    OVERDUE = "überfällig"
    DUE_TODAY = "heute fällig"
    DUE_SOON = "bald fällig"
    NONE = "nicht dringend"  # keine Frist, Frist später als bald oder erledigt

    @property
    def is_due(self) -> bool:
        """``True`` für „fällig“ im Sinne des Glossars: überfällig oder heute fällig."""
        # „Bald fällig“ zählt nicht als fällig, es wird nur gelb markiert
        return self in (Urgency.OVERDUE, Urgency.DUE_TODAY)


# --- Aufgabe --------------------------------------------------------------------


@dataclass(frozen=True)
class Task:
    """Eine Aufgabe (Glossar „Aufgabe“). Unveränderlich; Änderungen erzeugen ein neues Objekt.

    Der Konstruktor prüft die Invarianten. Weil ``dataclasses.replace`` ihn erneut
    durchläuft, gilt das auch für jede Änderung: Ein ungültiges ``Task``-Objekt gibt es nicht.

    Attributes:
        id: Eindeutige ID, mindestens 1 (REQ-03).
        title: Titel ohne Leerzeichen am Rand, 1 bis 100 Zeichen (REQ-02).
        description: Beschreibung mit höchstens 500 Zeichen, leer erlaubt (REQ-06).
        priority: Priorität (REQ-05, REQ-10).
        due: Frist oder ``None`` für „keine Frist“ (REQ-11).
        status: Bearbeitungsstand (REQ-05, REQ-13).

    Raises:
        ValidationError: Wenn eine Invariante verletzt ist.
    """

    # Die Felder einer Aufgabe; was hinter „=“ steht, ist der Standardwert
    id: int
    title: str
    description: str = ""
    priority: Priority = Priority.MEDIUM
    due: date | None = None
    status: Status = Status.OPEN

    def __post_init__(self) -> None:
        """Prüft die Invarianten (Detailentwurf 1.3, Notiz am Klassendiagramm)."""
        # Läuft bei jedem neuen und jedem geänderten Task. Deshalb muss keine andere
        # Klasse diese Regeln noch einmal prüfen (Information Hiding).
        # Regel 1: IDs beginnen bei 1
        if self.id < 1:
            raise ValidationError(f"Ungültige ID {self.id}. Eine ID ist mindestens 1.")
        # Regel 2: Titel nicht leer (auch nicht nur Leerzeichen)
        if not self.title.strip():
            raise ValidationError("Der Titel darf nicht leer sein.")
        # Regel 3: Leerzeichen am Rand werden nicht still entfernt, sondern gemeldet; das Entfernen
        # machen die Oberflächen vorher bewusst (REQ-02)
        if self.title != self.title.strip():
            raise ValidationError("Der Titel darf nicht mit Leerzeichen beginnen oder enden.")
        # Regel 4: Titel höchstens 100 Zeichen; Meldung nennt die eingegebene Länge
        if len(self.title) > MAX_TITLE_LENGTH:
            raise ValidationError(
                f"Der Titel darf höchstens {MAX_TITLE_LENGTH} Zeichen lang sein "
                f"(eingegeben: {len(self.title)})."
            )
        # Regel 5: Beschreibung höchstens 500 Zeichen
        if len(self.description) > MAX_DESCRIPTION_LENGTH:
            raise ValidationError(
                f"Die Beschreibung darf höchstens {MAX_DESCRIPTION_LENGTH} Zeichen lang sein "
                f"(eingegeben: {len(self.description)})."
            )

    def is_overdue(self, today: date) -> bool:
        """Prüft, ob die Aufgabe überfällig ist (Glossar „Überfällig“, REQ-18).

        Args:
            today: Das heutige Datum; wird übergeben, damit die Regel ohne Uhr testbar ist.

        Returns:
            ``True``, wenn eine Frist gesetzt ist, sie vor ``today`` liegt und die Aufgabe
            nicht erledigt ist.
        """
        # Nutzt urgency, damit die Regel „überfällig“ nur an einer Stelle steht (DRY)
        return self.urgency(today) is Urgency.OVERDUE

    def days_until_due(self, today: date) -> int | None:
        """Tage von ``today`` bis zur Frist: negativ = vorbei, 0 = heute, ``None`` = keine Frist."""
        # Datum minus Datum ergibt einen Abstand; .days ist die Zahl der Tage
        return (self.due - today).days if self.due is not None else None

    def urgency(self, today: date) -> Urgency:
        """Bestimmt die Dringlichkeit nach dem Glossar (überfällig, heute fällig, bald fällig).

        Args:
            today: Das heutige Datum.

        Returns:
            ``Urgency.NONE`` für erledigte Aufgaben und Aufgaben ohne Frist, sonst die Stufe
            nach der Zahl der Tage bis zur Frist (bald fällig: 1 bis ``DUE_SOON_DAYS``).
        """
        days = self.days_until_due(today)
        # Erledigte Aufgaben sind nie dringend, auch mit vergangener Frist (AK-10.2)
        if days is None or self.status is Status.DONE:
            return Urgency.NONE
        # Danach nach Tagen bis zur Frist einstufen
        if days < 0:
            return Urgency.OVERDUE
        if days == 0:
            return Urgency.DUE_TODAY
        if days <= DUE_SOON_DAYS:
            return Urgency.DUE_SOON
        return Urgency.NONE


@dataclass(frozen=True)
class TaskInfo:
    """Eine Aufgabe zusammen mit ihren Angaben, die vom heutigen Datum abhängen.

    So brauchen die Oberflächen weder eine Uhr noch die Geschäftsregeln (REQ-18, REQ-21,
    REQ-23).

    Erzeugt wird es mit ``TaskInfo.of(task, today)``, damit die Angaben immer zur Aufgabe
    und zum Datum passen.

    Attributes:
        task: Die Aufgabe.
        urgency: Dringlichkeit am Abfragetag (CR-03).
        days_until_due: Tage bis zur Frist, ``None`` ohne Frist (für „in 2 Tagen“, CR-03).
    """

    # Die Aufgabe selbst und die für heute berechneten Angaben
    task: Task
    urgency: Urgency
    days_until_due: int | None

    @classmethod
    def of(cls, task: Task, today: date) -> TaskInfo:
        """Berechnet die Angaben einer Aufgabe für den Tag ``today``."""
        # Beide Angaben werden hier einmal berechnet, die Oberflächen lesen sie nur
        return cls(task, task.urgency(today), task.days_until_due(today))

    @property
    def is_overdue(self) -> bool:
        """Ob die Aufgabe am Abfragetag überfällig ist (REQ-18)."""
        return self.urgency is Urgency.OVERDUE


@dataclass(frozen=True)
class TaskOverview:
    """Kennzahlen über alle Aufgaben und die fälligen Aufgaben (REQ-24, REQ-25, REQ-26).

    Attributes:
        today: Das Datum, für das die Zahlen gelten.
        total: Anzahl aller Aufgaben.
        done: Anzahl erledigter Aufgaben.
        overdue: Anzahl überfälliger Aufgaben.
        due_today: Anzahl heute fälliger Aufgaben.
        due_soon: Anzahl bald fälliger Aufgaben.
        due_tasks: Die fälligen Aufgaben, die überfälligen zuerst, dann nach Frist und ID.
    """

    # Alle Zahlen für die Kacheln der Weboberfläche und die Erinnerungszeile
    today: date
    total: int
    done: int
    overdue: int
    due_today: int
    due_soon: int
    due_tasks: tuple[TaskInfo, ...]

    @property
    def open(self) -> int:
        """Anzahl der nicht erledigten Aufgaben."""
        # Offen = alle minus erledigte
        return self.total - self.done

    @property
    def due(self) -> int:
        """Anzahl der fälligen Aufgaben (überfällig oder heute fällig)."""
        # Fällig = überfällig plus heute fällig
        return self.overdue + self.due_today


# --- Sammlung aller Aufgaben ------------------------------------------------------


class TaskCollection:
    """Alle gespeicherten Aufgaben und der Zähler für die nächste ID.

    Die Suche nach einer ID gibt es nur hier (DRY). IDs gelöschter Aufgaben werden nie
    wiederverwendet, weil der Zähler beim Löschen nicht zurückgesetzt wird (REQ-03).

    Args:
        tasks: Vorhandene Aufgaben.
        next_id: Nächste zu vergebende ID; muss größer als jede vorhandene ID sein.

    Raises:
        ValueError: Wenn IDs doppelt sind oder ``next_id`` nicht passt. Das ist ein
            Programmier- oder Datenfehler, keine Nutzereingabe.
    """

    def __init__(self, tasks: Iterable[Task] = (), next_id: int = 1) -> None:
        # Wörterbuch ID → Aufgabe: Suchen nach ID geht direkt, ohne die Liste zu durchlaufen
        self._tasks: dict[int, Task] = {}
        # Vorhandene Aufgaben übernehmen und dabei doppelte IDs erkennen
        for task in tasks:
            if task.id in self._tasks:
                raise ValueError(f"ID {task.id} kommt mehrfach vor.")
            self._tasks[task.id] = task
        # Schutz gegen eine beschädigte Datei: sonst bekäme eine neue Aufgabe eine ID,
        # die es schon gibt (REQ-03)
        if next_id < 1 or any(task_id >= next_id for task_id in self._tasks):
            raise ValueError(f"next_id {next_id} muss größer als jede vorhandene ID sein.")
        # Zähler für die nächste neue ID
        self._next_id = next_id

    def next_id(self) -> int:
        """Liefert die nächste zu vergebende ID, ohne sie zu verbrauchen."""
        return self._next_id

    def issue_id(self) -> int:
        """Gibt die nächste ID aus und erhöht den Zähler (REQ-03).

        Returns:
            Eine ID, die noch nie vergeben wurde.
        """
        # Aktuellen Zählerstand ausgeben und danach um eins erhöhen
        task_id = self._next_id
        self._next_id += 1
        return task_id

    def add(self, task: Task) -> None:
        """Fügt eine neue Aufgabe hinzu.

        Args:
            task: Aufgabe mit einer zuvor über ``issue_id`` vergebenen ID.

        Raises:
            ValueError: Wenn die ID schon belegt ist oder nicht über ``issue_id`` vergeben wurde.
        """
        if task.id in self._tasks:
            raise ValueError(f"ID {task.id} ist bereits vergeben.")
        # Schutz: nur IDs aus issue_id(), sonst könnte später eine ID doppelt vergeben werden
        if task.id >= self._next_id:
            raise ValueError(f"ID {task.id} wurde nicht über issue_id() vergeben.")
        self._tasks[task.id] = task

    def get(self, task_id: int) -> Task:
        """Liefert die Aufgabe mit der angegebenen ID.

        Raises:
            TaskNotFoundError: Wenn es keine Aufgabe mit dieser ID gibt (REQ-08).
        """
        try:
            return self._tasks[task_id]
        except KeyError:
            # „from None“ versteckt den technischen KeyError; der Nutzer sieht nur die
            # deutsche Meldung „Aufgabe mit ID … nicht gefunden.“ (REQ-08)
            raise TaskNotFoundError(task_id) from None

    def replace(self, task: Task) -> None:
        """Ersetzt eine vorhandene Aufgabe durch ihre geänderte Fassung (gleiche ID).

        Raises:
            TaskNotFoundError: Wenn es keine Aufgabe mit dieser ID gibt (REQ-08).
        """
        self.get(task.id)  # wirft TaskNotFoundError, falls es die Aufgabe nicht gibt
        self._tasks[task.id] = task

    def remove(self, task_id: int) -> None:
        """Entfernt die Aufgabe mit der angegebenen ID; der ID-Zähler bleibt unverändert.

        Raises:
            TaskNotFoundError: Wenn es keine Aufgabe mit dieser ID gibt (REQ-08).
        """
        self.get(task_id)  # wirft TaskNotFoundError, falls es die Aufgabe nicht gibt
        del self._tasks[task_id]  # _next_id bleibt: die ID wird nie neu vergeben (REQ-03)

    def all(self) -> list[Task]:
        """Liefert alle Aufgaben aufsteigend nach ID (REQ-14)."""
        # IDs sortieren und die Aufgaben in dieser Reihenfolge zurückgeben
        return [self._tasks[task_id] for task_id in sorted(self._tasks)]
