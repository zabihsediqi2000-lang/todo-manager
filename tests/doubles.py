"""Test-Doubles (Attrappen) für ITaskRepository, IClock und IMailer (ADR-004, CR-04).

Sie liegen nur in ``tests/`` und gehören nicht zum ausgelieferten Programm.

Warum? So prüfen die Tests die Geschäftslogik schnell und ohne Nebenwirkungen: keine
echte Datei, ein festes Datum, kein echter Mailversand.

Entstanden am 08.12.2026 (#18, v0.3); ``FakeMailer`` seit CR-04 (#72).
"""

from datetime import date

from todo_manager.model import Task, TaskCollection


class InMemoryTaskRepository:
    """Speichert Aufgaben im Arbeitsspeicher statt in einer Datei.

    ``load`` liefert bei jedem Aufruf eine neue Sammlung aus dem zuletzt gespeicherten
    Stand. Änderungen ohne ``save`` gehen dadurch verloren, genau wie bei der Datei.

    Attributes:
        save_count: Wie oft ``save`` aufgerufen wurde (zum Prüfen von REQ-19).
    """

    def __init__(self, tasks: list[Task] | None = None, next_id: int | None = None) -> None:
        self._tasks = list(tasks or [])
        self._next_id = (
            next_id if next_id is not None else max((t.id for t in self._tasks), default=0) + 1
        )
        self.save_count = 0

    def load(self) -> TaskCollection:
        """Liefert eine neue Sammlung mit dem gespeicherten Stand."""
        return TaskCollection(self._tasks, self._next_id)

    def save(self, collection: TaskCollection) -> None:
        """Merkt sich den Stand der Sammlung."""
        self._tasks = collection.all()
        self._next_id = collection.next_id()
        self.save_count += 1


class FixedClock:
    """Uhr mit festem Datum, damit Tests zu „überfällig“ immer gleich ausgehen."""

    def __init__(self, today: date) -> None:
        self._today = today

    def today(self) -> date:
        """Gibt das feste Datum zurück."""
        return self._today


class FakeMailer:
    """Attrappe für IMailer (CR-04): merkt sich E-Mails, statt sie zu senden.

    Args:
        recipient: Angezeigter Empfänger.
        error: Ausnahme, die ``send`` werfen soll, z. B. ein ``MailError``.

    Attributes:
        sent: Gesendete E-Mails als Paare (Betreff, Text).
    """

    def __init__(self, recipient: str = "ich@example.org", error: Exception | None = None):
        self.recipient = recipient
        self._error = error
        self.sent: list[tuple[str, str]] = []

    def send(self, subject: str, body: str) -> None:
        """Wirft den vorgegebenen Fehler oder merkt sich die E-Mail."""
        if self._error is not None:
            raise self._error
        self.sent.append((subject, body))
