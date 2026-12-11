# 1 Klassendiagramm

Der Detailentwurf verfeinert die Komponenten der [Architektur](../architecture/03-komponenten-und-schnittstellen.md) zu Klassen. Die Bezeichner im Code sind englisch (Python-Konvention); alles, was der Nutzer sieht (Befehle, Meldungen, gespeicherte Werte), ist deutsch.

## 1.1 Übersicht

```mermaid
classDiagram
    direction TB

    class CommandLineInterface {
        +CommandLineInterface(service: TaskService, input_func: Callable, out: TextIO, err: TextIO, mailer_factory: Callable)
        +run(argv: list~str~) int
        -_build_parser() ArgumentParser
        -_cmd_new(args: Namespace) None
        -_cmd_edit(args: Namespace) None
        -_cmd_delete(args: Namespace) None
        -_cmd_status(args: Namespace) None
        -_cmd_list(args: Namespace) None
        -_cmd_show(args: Namespace) None
        -_cmd_remind(args: Namespace) None
        -_send_reminder_mail() None
        -_format_table(items: list~TaskInfo~) str
        -_format_details(info: TaskInfo) str
    }

    class WebInterface {
        -_service: TaskService
        +WebInterface(service: TaskService)
        +handle(method: str, target: str, form: Mapping) Response
        -_show_list() Response
        -_create() Response
        -_show_details(task_id: int) Response
        -_show_edit(task_id: int) Response
        -_edit(task_id: int) Response
        -_change_status(task_id: int) Response
        -_confirm_delete(task_id: int) Response
        -_delete(task_id: int) Response
        -_reminders() Response
        -_static_file(name: str) Response
    }

    class Response {
        <<dataclass frozen>>
        +status: int
        +body: str
        +content_type: str
        +headers: dict~str, str~
    }

    class web_views {
        <<module>>
        +list_page(items, overview, filters, form, success, error) str
        +reminder_text(overview: TaskOverview) str
        +relative_due(days: int) str
        +detail_page(info: TaskInfo, success: str) str
        +edit_page(task_id: int, values: Mapping, error: str) str
        +delete_page(task: Task) str
        +error_page(title: str, message: str) str
    }

    class TaskService {
        +TaskService(repository: ITaskRepository, clock: IClock)
        +create_task(title: str, description: str, priority: Priority, due: date) Task
        +get_task(task_id: int) Task
        +get_task_info(task_id: int) TaskInfo
        +update_task(task_id: int, title: str, description: str, priority: Priority, due: date, clear_due: bool) Task
        +change_status(task_id: int, status: Status) Task
        +delete_task(task_id: int) None
        +list_tasks(status: Status, priority: Priority, sort_by: SortKey) list~TaskInfo~
        +get_overview() TaskOverview
        +send_reminder(mailer: IMailer) TaskOverview
    }

    class IMailer {
        <<interface>>
        +recipient: str
        +send(subject: str, body: str) None
    }

    class SmtpMailer {
        -_settings: MailSettings
        +SmtpMailer(settings: MailSettings)
        +recipient: str
        +send(subject: str, body: str) None
    }

    class MailSettings {
        <<dataclass frozen>>
        +server: str
        +port: int
        +user: str
        -password: str
        +recipient: str
        +from_env(env: Mapping) MailSettings$
    }

    class ITaskRepository {
        <<interface>>
        +load() TaskCollection
        +save(collection: TaskCollection) None
    }

    class IClock {
        <<interface>>
        +today() date
    }

    class JsonTaskRepository {
        -_path: Path
        +JsonTaskRepository(path: Path)
        +load() TaskCollection
        +save(collection: TaskCollection) None
        -_collection_from_json(text: str) TaskCollection
        -_task_to_dict(task: Task) dict
        -_task_from_dict(data: dict) Task
    }

    class SystemClock {
        +today() date
    }

    class InMemoryTaskRepository {
        <<test double>>
        +load() TaskCollection
        +save(collection: TaskCollection) None
    }

    class FixedClock {
        <<test double>>
        -_today: date
        +today() date
    }

    class FakeMailer {
        <<test double>>
        +recipient: str
        +sent: list
        +send(subject: str, body: str) None
    }

    class TaskCollection {
        -_tasks: dict~int, Task~
        -_next_id: int
        +TaskCollection(tasks: list~Task~, next_id: int)
        +next_id() int
        +issue_id() int
        +add(task: Task) None
        +get(task_id: int) Task
        +replace(task: Task) None
        +remove(task_id: int) None
        +all() list~Task~
    }

    class Task {
        <<dataclass frozen>>
        +id: int
        +title: str
        +description: str
        +priority: Priority
        +due: date [0..1]
        +status: Status
        +is_overdue(today: date) bool
        +days_until_due(today: date) int [0..1]
        +urgency(today: date) Urgency
    }

    class TaskInfo {
        <<dataclass frozen>>
        +task: Task
        +urgency: Urgency
        +days_until_due: int [0..1]
        +is_overdue: bool «property»
        +of(task: Task, today: date) TaskInfo$
    }

    class TaskOverview {
        <<dataclass frozen>>
        +today: date
        +total: int
        +done: int
        +overdue: int
        +due_today: int
        +due_soon: int
        +due_tasks: tuple~TaskInfo~
        +open: int «property»
        +due: int «property»
    }

    class Urgency {
        <<enumeration>>
        OVERDUE
        DUE_TODAY
        DUE_SOON
        NONE
        +is_due: bool «property»
    }

    class Priority {
        <<enumeration>>
        HIGH
        MEDIUM
        LOW
        +rank() int
        +from_text(text: str) Priority$
    }

    class Status {
        <<enumeration>>
        OPEN
        IN_PROGRESS
        DONE
        +from_text(text: str) Status$
    }

    class SortKey {
        <<enumeration>>
        DUE
        PRIORITY
    }

    CommandLineInterface --> "1" TaskService : nutzt
    WebInterface --> "1" TaskService : nutzt
    WebInterface ..> Response : «create»
    WebInterface ..> web_views : «use»
    web_views ..> TaskInfo : «use»
    TaskService --> "1" ITaskRepository : lädt und speichert über
    TaskService --> "1" IClock : fragt Datum ab
    JsonTaskRepository ..|> ITaskRepository
    InMemoryTaskRepository ..|> ITaskRepository
    SystemClock ..|> IClock
    SmtpMailer ..|> IMailer
    SmtpMailer --> "1" MailSettings
    TaskService ..> IMailer : «use»
    CommandLineInterface ..> IMailer : erzeugt über mailer_factory
    FixedClock ..|> IClock
    FakeMailer ..|> IMailer
    TaskCollection "1" *-- "0..*" Task : enthält
    TaskInfo --> "1" Task
    TaskService ..> TaskCollection : «use»
    TaskService ..> TaskInfo : «create»
    JsonTaskRepository ..> TaskCollection : «create»
    Task ..> Priority
    Task ..> Status
    TaskService ..> SortKey : «use»
    Task ..> Urgency : «create»
    TaskInfo --> "1" Urgency
    TaskOverview o-- "0..*" TaskInfo : fällige Aufgaben
    TaskService ..> TaskOverview : «create»
    web_views ..> TaskOverview : «use»

    note for Task "Invarianten, geprüft beim Erzeugen:\nid ≥ 1\ntitle ohne Leerzeichen am Rand, 1..100 Zeichen\ndescription höchstens 500 Zeichen"
```

**Lesehilfe (UML-Notation nach Foliensatz „Softwaredesign“ und Kursbuch Kap. 4):**

| Notation | Bedeutung hier |
|---|---|
| `+` / `-` | öffentlich / privat. In Python ist „privat“ eine Konvention: Der Name beginnt mit `_`. |
| `$` hinter einer Operation (unterstrichen dargestellt) | Klassenoperation (`@classmethod`), z. B. `Priority.from_text("Hoch")` |
| `«interface»` mit gestricheltem Pfeil und leerer Spitze (`..\|>`) | **Realisierung**: `JsonTaskRepository` und `InMemoryTaskRepository` setzen `ITaskRepository` um |
| durchgezogener Pfeil mit Multiplizität | **gerichtete Assoziation**: Der `TaskService` kennt genau ein Repository und genau eine Uhr. Diese Referenzen sind im Code private Attribute (`_repository`, `_clock`) und werden deshalb nicht zusätzlich im Klassenkasten aufgeführt. |
| gefüllte Raute (`*--`) | **Komposition**: Eine `TaskCollection` besteht aus 0..* Aufgaben. Die Aufgaben gehören zu genau einer Sammlung und existieren im Programm nicht unabhängig davon. |
| gestrichelter Pfeil `«use»` / `«create»` | **Abhängigkeit**: Die Klasse verwendet bzw. erzeugt Objekte der anderen Klasse, ohne sie dauerhaft zu halten |
| `«dataclass frozen»` | unveränderliches Objekt: Alle Attribute sind `{readOnly}`. Eine Änderung erzeugt ein neues Objekt (`dataclasses.replace`). |
| Notiz (Kasten mit Eselsohr) | Einschränkung (Constraint), hier die Invarianten von `Task` |
| `[0..1]` | optionaler Wert (`None` erlaubt), z. B. eine Aufgabe ohne Frist |
| `«test double»` | Klasse liegt nur in `tests/`, nicht im ausgelieferten Programm |
| `«module»` | keine Klasse, sondern ein Python-Modul mit Funktionen (`web_views.py`); so dargestellt, damit die Abhängigkeit sichtbar ist |

**Vereinfachungen im Diagramm:** Standardwerte von Parametern (z. B. `priority = Priority.MEDIUM`) und optionale Parameter (`[0..1]`) der Service-Operationen stehen in Abschnitt 1.3, damit das Diagramm lesbar bleibt. Die Ausnahmeklassen zeigt Abschnitt 1.2.

## 1.2 Ausnahmen

```mermaid
classDiagram
    direction LR
    class TodoError {
        <<exception>>
        +message: str
    }
    class ValidationError {
        <<exception>>
    }
    class TaskNotFoundError {
        <<exception>>
        +task_id: int
    }
    class StorageError {
        <<exception>>
        +path: Path
    }
    class MailError {
        <<exception>>
    }
    TodoError <|-- ValidationError
    TodoError <|-- TaskNotFoundError
    TodoError <|-- StorageError
    TodoError <|-- MailError
```

| Ausnahme | Wird geworfen von | Beispielmeldung | Anforderung |
|---|---|---|---|
| `ValidationError` | `Task` beim Erzeugen (Titel, Beschreibung), `Priority.from_text`, `Status.from_text`, `parse_date` (über CLI und `web.parse_due`) | „Ungültige Priorität „dringend“. Erlaubt: hoch, mittel, niedrig.“ | REQ-02, 06, 10, 12, 13, NFR-04 |
| `TaskNotFoundError` | `TaskCollection.get`, `.replace`, `.remove` | „Aufgabe mit ID 7 nicht gefunden.“ | REQ-08 |
| `StorageError` | `JsonTaskRepository` | „Datendatei C:\…\tasks.json ist beschädigt und wurde nicht verändert (Aufgabe 3: Frist „2027-02-30“ ist kein gültiges Datum).“ | NFR-02 |
| `MailError` *(CR-04)* | `MailSettings.from_env`, `SmtpMailer.send` | „Mail-Einstellungen fehlen: TODO_MAIL_PASSWORT. Einrichtung: README, …“ | REQ-28 |

Alle vier erben von `TodoError`. So können CLI und Web je an **einer** Stelle alle fachlichen Fehler abfangen (`except TodoError`): die CLI gibt die Meldung aus und liefert Exit-Code 1, das Web zeigt eine Fehlerseite mit passendem HTTP-Status. Vererbung ist hier passend, weil es eine echte und stabile „ist-ein“-Beziehung ist (Folie 35: Vererbung nur für echte ist-ein-Beziehungen).

## 1.3 Klassen im Einzelnen

### Domain (`model.py`, Geschäftslogikschicht)

| Element | Beschreibung |
|---|---|
| **`Priority`** | Aufzählung `HIGH = "hoch"`, `MEDIUM = "mittel"`, `LOW = "niedrig"`. `rank()` liefert 0/1/2 für die Sortierung nach REQ-17 (hoch zuerst). `from_text(text)` wandelt eine Eingabe ohne Beachtung der Groß-/Kleinschreibung um (Glossar „Erlaubter Wert“) oder wirft `ValidationError` mit den erlaubten Werten. |
| **`Status`** | Aufzählung `OPEN = "offen"`, `IN_PROGRESS = "in Bearbeitung"`, `DONE = "erledigt"`; `from_text` wie bei `Priority`. Gespeichert und angezeigt wird die Schreibweise aus dem Glossar. |
| **`SortKey`** | Aufzählung `DUE = "frist"`, `PRIORITY = "prioritaet"` für REQ-17. |
| **`Task`** | Eine Aufgabe (Glossar „Aufgabe“). Unveränderlich (`@dataclass(frozen=True)`). `is_overdue(today)` ist genau die Glossar-Definition: `due is not None and due < today and status is not Status.DONE`. Die Regel steht in der Klasse, die die Daten besitzt (Information Expert), und damit an genau einer Stelle (DRY). **Invarianten:** `__post_init__` prüft beim Erzeugen, dass `id ≥ 1` ist, der Titel keine Leerzeichen am Rand hat und 1–100 Zeichen lang ist und die Beschreibung höchstens 500 Zeichen hat. Sonst wirft der Konstruktor `ValidationError`. Weil `dataclasses.replace` den Konstruktor erneut durchläuft, gilt das auch für jede Änderung. **Ein ungültiges `Task`-Objekt kann es damit nicht geben**, egal ob es aus einer Eingabe oder aus der Datei stammt. |
| **`TaskCollection`** | Alle Aufgaben plus Zähler für die nächste ID. `issue_id()` gibt die nächste ID aus und erhöht den Zähler. IDs gelöschter Aufgaben werden so nie wiederverwendet (REQ-03, Glossar). `get`, `replace` und `remove` werfen `TaskNotFoundError` (REQ-08). Die Suche nach einer ID gibt es nur hier (DRY). `all()` liefert die Aufgaben aufsteigend nach ID (REQ-14). Der Konstruktor prüft die Invarianten (IDs eindeutig, `next_id` größer als jede ID) und wirft sonst `ValueError`; ebenso `add`, wenn die ID schon belegt ist oder nicht über `issue_id()` vergeben wurde. `ValueError` statt `ValidationError`, weil das ein Programmier- oder Datenfehler ist, keine falsche Eingabe des Nutzers. |
| **`TaskInfo`** | Ergebnis von `list_tasks` und `get_task_info`: eine Aufgabe mit ihrer Dringlichkeit und den Tagen bis zur Frist am Abfragetag. Erzeugt wird es mit `TaskInfo.of(task, today)`, damit die Angaben immer zusammenpassen; `is_overdue` ist daraus abgeleitet. So brauchen CLI und Web keine Uhr und keine Geschäftsregel. *(erweitert durch CR-03)* |
| **`Urgency`** | Aufzählung der Dringlichkeit nach dem Glossar *(CR-03)*: `OVERDUE`, `DUE_TODAY`, `DUE_SOON` (Frist 1 bis `DUE_SOON_DAYS` = 3 Tage später), `NONE` (keine Frist, später oder erledigt). `is_due` ist `True` für „fällig“ (überfällig oder heute). Berechnet wird sie von `Task.urgency(today)` – wie `is_overdue` in der Klasse, die die Daten besitzt (Information Expert); `is_overdue` nutzt jetzt `urgency`, damit es die Regel nur einmal gibt (DRY). |
| **`TaskOverview`** | Ergebnis von `get_overview` *(CR-03)*: Zahlen über **alle** Aufgaben (gesamt, erledigt, überfällig, heute fällig, bald fällig) und die fälligen Aufgaben, die älteste Frist zuerst. Grundlage für Kennzahlen (REQ-24), Erinnerungshinweis (REQ-25) und `/erinnerungen` (REQ-26). |
| **Konstanten** | `MAX_TITLE_LENGTH = 100`, `MAX_DESCRIPTION_LENGTH = 500` (Glossar). Sie werden für Prüfung **und** Hilfetexte verwendet (DRY). `DUE_SOON_DAYS = 3` (Glossar „Bald fällig“), `DATE_FORMAT` und `DATE_EXAMPLE` für das Datumsformat TT.MM.JJJJ. |
| **`format_date(value)`, `parse_date(text)`** | Datum als TT.MM.JJJJ ausgeben bzw. einlesen (Glossar „Frist“, REQ-11, REQ-12). `parse_date` wirft `ValidationError` mit Beispiel, auch für unmögliche Daten wie 31.02.2026. Beide Oberflächen und der Text der Erinnerungs-E-Mail nutzen diese Funktionen, damit das Format nur an einer Stelle steht (DRY, im Review #74 zusammengeführt). |

### TaskService und Schnittstellen (`service.py`, Geschäftslogikschicht)

| Operation | Ablauf | Anforderungen |
|---|---|---|
| `TaskService(repository, clock)` | Abhängigkeiten werden im Konstruktor übergeben (Dependency Injection, [ADR-004](../architecture/adr/ADR-004-schnittstellen-und-dependency-injection.md)) | QS-1 |
| `create_task(title, description="", priority=Priority.MEDIUM, due=None)` | laden → `issue_id()` → `Task(id, title.strip(), ..., status=Status.OPEN)`; der Konstruktor prüft die Invarianten → `add` → speichern. Bei `ValidationError` wird nichts gespeichert. | REQ-01–03, 05, 06, 19 |
| `get_task(task_id)` | laden → `get` | REQ-08, REQ-09 (Titel vor dem Löschen anzeigen) |
| `get_task_info(task_id)` | laden → `get` → `TaskInfo.of(task, clock.today())` | REQ-08, REQ-21 |
| `update_task(task_id, *, title=None, description=None, priority=None, due=None, clear_due=False)` | Nur übergebene Felder ändern (`None` = unverändert); `clear_due=True` entfernt die Frist. Ein neuer Titel wird getrimmt. `dataclasses.replace` erzeugt die geänderte `Task` und prüft dabei die Invarianten → `replace` → speichern. `due` und `clear_due=True` zugleich ist ein Programmierfehler (`ValueError`); CLI und Web lassen nur eines zu. | REQ-02, 06, 07, 10, 11, 19 |
| `change_status(task_id, status)` | laden → neue `Task` mit Status → `replace` → speichern | REQ-13, 19 |
| `delete_task(task_id)` | laden → `remove` → speichern. Die **Bestätigung** fragt vorher die Präsentation ab (Dialog): CLI mit „j“, Web mit einer Rückfrageseite. | REQ-09, 19 |
| `list_tasks(status=None, priority=None, sort_by=None)` | laden → `all()` → filtern (beide Filter mit UND) → sortieren → je Aufgabe `TaskInfo.of(task, clock.today())` | REQ-14, 16, 17, 18, 20, 23 |
| `get_overview()` *(CR-03)* | laden → `all()` → je Aufgabe `TaskInfo.of(task, clock.today())` → zählen nach `Urgency` und Status; fällige Aufgaben nach Frist und ID sortieren → `TaskOverview`. Ohne Filter, damit die Zahlen immer für alle Aufgaben gelten. | REQ-24, REQ-25, REQ-26 |
| `send_reminder(mailer)` *(CR-04)* | `get_overview()` → nur wenn etwas fällig ist: `reminder_mail(overview)` erzeugt Betreff und Text → `mailer.send`. Gibt die Übersicht zurück, damit die CLI melden kann, ob gesendet wurde. Der Mailer wird nur hier übergeben, nicht im Konstruktor: Alle anderen Abläufe brauchen ihn nicht. | REQ-27, AK-16.1, AK-16.2 |
| `reminder_mail(overview)`, `describe_due_task(info)` *(CR-04, Modulfunktionen)* | Betreff „To-do-Manager: 2 Aufgaben fällig (10.12.2026)“ und Text mit einer Zeile je fälliger Aufgabe, z. B. „Steuer abgeben – überfällig (Frist 05.12.2026)“. Nur Titel, Art und Frist, keine Beschreibung (NFR-05). `describe_due_task` nutzt auch `todo erinnern` für die Ausgabe im Terminal. | REQ-27, NFR-05 |

**Sortierung (REQ-17):** Die Sortierregeln stehen in einer Tabelle `SortKey → Schlüsselfunktion` (Strategy in funktionaler Form, siehe [04](04-entwurfsprinzipien-und-muster.md#43-strategy-in-funktionaler-form-sortierung)):

| `sort_by` | Schlüssel | Wirkung |
|---|---|---|
| `None` | `(task.id)` | nach ID (REQ-14) |
| `SortKey.DUE` | `(task.due is None, task.due, task.id)` | Frist aufsteigend, ohne Frist ans Ende, bei Gleichstand nach ID |
| `SortKey.PRIORITY` | `(task.priority.rank(), task.id)` | hoch → mittel → niedrig, bei Gleichstand nach ID |

Weil Python stabil sortiert und zuerst gefiltert wird, gilt „erst filtern, dann sortieren“ (REQ-17) automatisch.

| Schnittstelle | Operationen | Vertrag |
|---|---|---|
| `ITaskRepository` (`typing.Protocol`) | `load() -> TaskCollection`, `save(collection) -> None` | `load` verändert nichts und liefert eine leere Sammlung, wenn noch keine Daten existieren. `save` ist alles-oder-nichts: Danach ist entweder der neue Stand vollständig gespeichert oder der alte unverändert. |
| `IClock` (`typing.Protocol`) | `today() -> date` | liefert das aktuelle Datum |
| `IMailer` (`typing.Protocol`, CR-04) | `recipient`, `send(subject, body) -> None` | sendet verschlüsselt an `recipient` oder wirft `MailError` ohne Passwort. Umgesetzt von `SmtpMailer`, im Test von `FakeMailer` ([ADR-004](../architecture/adr/ADR-004-schnittstellen-und-dependency-injection.md), [ADR-008](../architecture/adr/ADR-008-e-mail-mit-smtplib.md)). |

### Datenzugriff (`repository.py`, `clock.py`)

| Element | Beschreibung |
|---|---|
| **`JsonTaskRepository`** | Liest und schreibt die Datei nach dem [Datenmodell](03-datenmodell.md). `save` schreibt atomar (temporäre Datei, `os.fsync`, `os.replace`; [ADR-002](../architecture/adr/ADR-002-json-datei-mit-atomarem-schreiben.md), [Sequenz 2.4](02-sequenzdiagramme.md#24-sd-speichern-atomares-schreiben)). Formatfehler beim Laden werden zu `StorageError`; die Datei wird dann **nicht** überschrieben. |
| **`default_data_path()`** | Funktion im selben Modul: Wert der Umgebungsvariable `TODO_MANAGER_FILE` oder `~/.todo-manager/tasks.json` (`pathlib`, plattformneutral, NFR-08). |
| **`SystemClock`** | `today()` gibt `date.today()` zurück. |

### Präsentation (`cli.py`) und Einstiegspunkt (`__main__.py`)

| Element | Beschreibung |
|---|---|
| **`CommandLineInterface`** | Baut den `argparse`-Parser ([ADR-003](../architecture/adr/ADR-003-argparse-fuer-die-kommandozeile.md)), ruft je Unterbefehl eine `_cmd_…`-Operation auf, wandelt Texte in Datentypen um, fragt die Löschbestätigung ab und formatiert die Tabelle. `run(argv)` fängt `TodoError` zentral ab, schreibt die Meldung nach `err` und gibt den Exit-Code zurück (0 = Erfolg, 1 = Fehler, 2 = falsche Befehlssyntax laut `argparse`). Eingabe (`input_func`) und Ausgaben (`out`, `err`) werden übergeben, damit die CLI ohne echtes Terminal testbar ist. |
| **`main(argv=None)`** in `__main__.py` | **Composition Root:** erzeugt `JsonTaskRepository(default_data_path())`, `SystemClock()`, `TaskService(...)` und `CommandLineInterface(...)` und ruft `run` auf. Seit CR-04 übergibt sie zusätzlich `mailer_factory`, die erst bei `erinnern --mail` einen `SmtpMailer` mit `MailSettings.from_env(os.environ)` erzeugt. Nur hier stehen konkrete Klassen zusammen. |

### Befehle der Kommandozeile

Gestartet wird mit `todo` (Eintrag in `pyproject.toml`) oder `python -m todo_manager`. Die Befehle sind deutsch, weil die Nutzer deutschsprachig sind (NFR-03). Umlaute werden in Befehlen vermieden, damit sie auf jeder Tastatur und in jedem Terminal funktionieren.

| Befehl | Beispiel | Use Case / REQ |
|---|---|---|
| `neu TITEL [-b TEXT] [-p PRIORITÄT] [-f TT.MM.JJJJ]` | `todo neu "Steuer abgeben" -p hoch -f 31.07.2027` | UC-01; REQ-01–06, 10–12 |
| `bearbeiten ID [-t TITEL] [-b TEXT] [-p PRIORITÄT] [-f TT.MM.JJJJ \| --keine-frist]` | `todo bearbeiten 3 -f 01.08.2027` | UC-02; REQ-02, 06–08, 10–12 |
| `loeschen ID` | `todo loeschen 3` → Rückfrage „(j/n)“ | UC-03; REQ-08, 09 |
| `status ID STATUS` | `todo status 3 erledigt`, `todo status 3 "in Bearbeitung"` | UC-04; REQ-08, 13 |
| `liste [--status STATUS] [--prioritaet PRIORITÄT] [--sortieren {frist,prioritaet}]` | `todo liste --status offen --sortieren frist` | UC-05, 07, 08; REQ-14–18 |
| `zeigen ID` | `todo zeigen 3` | UC-09; REQ-08, 21 |
| `erinnern [--mail]` *(CR-04)* | `todo erinnern`, `todo erinnern --mail` | UC-10; REQ-25, 27, 28 |

Optionen haben eine Kurz- und eine Langform (`-p` / `--prioritaet`, `-f` / `--frist`, `-b` / `--beschreibung`, `-t` / `--titel`).

**Festlegungen bei der Implementierung (#24):**
- `status ID STATUS` nimmt den Status auch ohne Anführungszeichen an (`todo status 3 in Bearbeitung`); die Wörter werden zusammengesetzt.
- `bearbeiten ID` ohne jede Option ist ein Fehler mit Beispiel („Keine Änderung angegeben. …“, Exit-Code 1). `-f` und `--keine-frist` zugleich lehnt `argparse` ab (Exit-Code 2).
- Eine ID, die keine Zahl ist, lehnt `argparse` mit deutscher Meldung ab („ungültige ID „abc“ …“, Exit-Code 2). Die übrigen Syntaxfehler von `argparse` bleiben englisch ([ADR-003](../architecture/adr/ADR-003-argparse-fuer-die-kommandozeile.md), Konsequenzen); Überschriften und Hilfetexte sind deutsch.
- Die Löschbestätigung ignoriert Leerzeichen am Rand und ein Byte-Order-Mark, das Windows PowerShell beim Weiterleiten (`"j" | todo loeschen 3`) voranstellt. Ohne Eingabe (Dateiende) und mit Strg+C wird abgebrochen („Löschen abgebrochen.“, Review #74).
- In der Tabelle steht eine fehlende Frist wie in der Detailanzeige als „–“.
- Zusätzliche private Hilfen, die das Diagramm der Lesbarkeit halber nicht zeigt: `_add_field_options` (gemeinsame Optionen von `neu` und `bearbeiten`, DRY), `_format_due` (Frist mit „ÜBERFÄLLIG“ für Tabelle und Details), `_print`/`_print_error` `_reminder_line` (Erinnerungszeile für `liste` und `erinnern`) sowie die Modulfunktion `_parse_id` und die Klassen `_Parser`/`_GermanHelpFormatter` für deutsche Hilfetexte. Ausgaben bei Erfolg: „Aufgabe 3 angelegt.“, „Aufgabe 3 geändert.“, „Aufgabe 3 gelöscht.“, „Löschen abgebrochen.“, „Status von Aufgabe 3: erledigt.“

**Tabellenausgabe (REQ-14, REQ-18):** Spalten `ID | Titel | Priorität | Frist | Status`, Frist als TT.MM.JJJJ. Bei überfälligen Aufgaben steht hinter der Frist „ÜBERFÄLLIG“, z. B. `05.12.2026 ÜBERFÄLLIG`. Ist die Liste leer, erscheint ohne Filter „Keine Aufgaben vorhanden.“ (REQ-15) und mit Filter „Keine Aufgaben passend zum Filter.“. Die zweite Meldung legt der Entwurf fest, weil REQ-15 nur den Fall „keine Aufgaben gespeichert“ regelt.
**Detailausgabe (REQ-21):** eine Zeile je Feld, fehlende Werte als „–“:

```text
ID:           1
Titel:        Steuer abgeben
Beschreibung: Belege liegen im Ordner
Priorität:    hoch
Frist:        31.07.2027
Status:       offen
```

Bei einer überfälligen Aufgabe steht hinter der Frist „ÜBERFÄLLIG“, wie in der Tabelle.

### Präsentation Web (`web.py`, `web_views.py`) und Einstiegspunkt (`web_main.py`) *(CR-02)*

| Element | Beschreibung |
|---|---|
| **`WebInterface`** | Setzt die Use Cases im Browser um: **eine Anfrage rein, eine `Response` raus**. `handle(method, target, form)` sucht in einer Routentabelle (Methode + Pfad) die passende private Operation, wandelt Formularwerte in Datentypen um (`Priority.from_text`, `Status.from_text`, `parse_due`) und ruft den `TaskService` auf. Wie `CommandLineInterface.run` fängt `handle` alle `TodoError` an **einer** Stelle ab und macht daraus eine Fehlerseite: `TaskNotFoundError` → 404, `StorageError` → 500, übrige → 400. Unbekannter Pfad → 404, falsche Methode → 405. `handle` braucht kein Netzwerk und ist deshalb ohne Server testbar (`tests/unit/test_web.py`). |
| **`Response`** | unveränderliche Antwort: Statuscode, Inhalt, MIME-Typ, weitere Header (z. B. `Location`). |
| **`parse_due(text)`** | Modulfunktion: leer → `None`; `JJJJ-MM-TT` → `date`; sonst `parse_date` aus dem Modell (TT.MM.JJJJ wie in der CLI, Textfeld „Frist (TT.MM.JJJJ)“, #62) mit derselben Meldung (REQ-11, REQ-12). |
| **`make_server(web, port)`** | erzeugt einen `HTTPServer` auf `127.0.0.1` mit einer inneren Klasse `Handler`, die nur zwischen HTTP und `WebInterface` übersetzt ([ADR-006](../architecture/adr/ADR-006-weboberflaeche-mit-http-server.md)). Der `Handler` lehnt Anfragen mit fremdem `Host` oder `Origin` mit 403 ab, Formulare über 64 KB mit 413, eine ungültige Längenangabe (`Content-Length`) mit 400 (Review #74), und setzt bei jeder Antwort die Sicherheits-Header (Content-Security-Policy, `nosniff`, Referrer-Policy) (NFR-05). Die Content-Security-Policy erlaubt seit CR-03 zusätzlich Skripte und Abfragen nur vom eigenen Server (`script-src 'self'; connect-src 'self'`). |
| **`web_views`** | Modul mit Funktionen, die HTML-Text erzeugen (Liste mit Formular, Details, Bearbeiten, Löschrückfrage, Fehlerseite). Jeder Text aus den Daten wird mit `html.escape` maskiert. Die Seiten enthalten **keinen eingebetteten JavaScript-Code**; seit CR-03 binden sie nur die Datei `erinnerung.js` ein (ADR-007). Über der Liste stehen Datum, Erinnerungshinweis und Kennzahlen; Zeilen sind nach `Urgency` rot oder gelb, erledigte mit grünem Haken. Getrennt von `web.py`, damit Ablauf (Controller-Teil) und Darstellung (View-Teil) je eine Datei haben (SRP). |
| **`static/style.css`** | Design: Farben als CSS-Variablen, Hell- und Dunkelmodus (`prefers-color-scheme`), Tabelle wird auf schmalen Bildschirmen zu Karten. Farbsprache seit CR-03: Rot = fällig, Gelb = bald fällig, Grün = erledigt; Prioritäten deshalb Lila, Blau, Grau. |
| **`SmtpMailer`, `MailSettings`** *(CR-04, `mail.py`, Datenzugriff/Infrastruktur)* | `MailSettings.from_env` liest `TODO_MAIL_SERVER`, `_PORT`, `_BENUTZER`, `_PASSWORT`, `_AN`, nennt fehlende Pflichtangaben und lehnt einen ungültigen Port, Adressen ohne gültiges `@` (#84) und Zeilenumbrüche ab; das Passwort ist mit `repr=False` vor Ausgaben geschützt. `SmtpMailer.send` verbindet sich über Port 465 mit SSL, sonst mit STARTTLS, meldet sich an und sendet; jeder Fehler wird zu `MailError` ohne Passwort (REQ-28); bei abgelehnter Anmeldung oder beendeter Verbindung nennt die Meldung Adresse und App-Passwort als mögliche Ursache (#84). Die `smtplib`-Klassen werden im Konstruktor übergeben, damit Tests sie durch eine Attrappe ersetzen können. |
| **`static/erinnerung.js`** *(CR-03)* | Fragt nach Erlaubnis für Systembenachrichtigungen, ruft beim Laden und alle 15 Minuten `/erinnerungen` ab und zeigt je fälliger Aufgabe höchstens einmal pro Tag eine Benachrichtigung; was schon gemeldet wurde, steht im `localStorage` des Browsers. Enthält keine Geschäftsregel ([ADR-007](../architecture/adr/ADR-007-javascript-fuer-systembenachrichtigungen.md)). |
| **`main(argv=None)`** in `web_main.py` | **zweite Composition Root:** verdrahtet dieselben Objekte wie `__main__.main`, aber mit `WebInterface` statt CLI, startet den Server und öffnet den Browser (`--port`, `--kein-browser`). Bei belegtem Port deutsche Meldung mit der Adresse der vielleicht schon laufenden Seite (#84) und Rückgabe 1; ein Port außerhalb 0–65535 wird mit deutscher Meldung abgelehnt (Exit-Code 2). |

### Seiten der Weboberfläche

| Methode und Pfad | Wirkung | Use Case / REQ |
|---|---|---|
| `GET /` (optional `?status=…&prioritaet=…&sortieren=…`) | Liste mit Filter, Sortierung und Formular „Neue Aufgabe“ | UC-05, 07, 08; REQ-14–18, 22 |
| `POST /aufgaben` | Aufgabe anlegen, danach Weiterleitung auf `/` mit Meldung | UC-01; REQ-01–06, 10–12 |
| `GET /aufgaben/ID` | Detailanzeige | UC-09; REQ-08, 21 |
| `GET` / `POST /aufgaben/ID/bearbeiten` | Formular mit allen Feldern / speichern; leere Frist entfernt die Frist | UC-02; REQ-02, 06–08, 10–12 |
| `POST /aufgaben/ID/status` | Status aus der Auswahlliste in der Tabelle setzen, Filter bleiben erhalten | UC-04; REQ-13 |
| `GET` / `POST /aufgaben/ID/loeschen` | Rückfrage mit Titel / erst nach „Ja, löschen“ wirklich löschen | UC-03; REQ-08, 09 |

**Festlegungen bei der Implementierung (#26):**
- Nach jedem erfolgreichen `POST` antwortet der Server mit einer Weiterleitung (303, **Post/Redirect/Get**). „Neu laden“ im Browser legt deshalb nichts doppelt an.
- Die Erfolgsmeldung („Aufgabe 3 angelegt.“) steht als fester **Code** in der Adresse (`?erfolg=angelegt&id=3`). Der Text entsteht auf dem Server; Text aus der Adresse wird nie ausgegeben.
- Bei einer ungültigen Eingabe erscheint dasselbe Formular erneut mit Meldung und den eingegebenen Werten (Status 400); gespeichert wird nichts.
- Bearbeiten im Browser schickt immer **alle** Felder. Deshalb heißt eine leere Frist „Frist entfernen“ (`clear_due=True`); in der CLI ist das die Option `--keine-frist`.

## 1.4 Zuordnung Klassen → Komponenten → Dateien

| Komponente (Architektur) | Klassen | Datei | Schicht |
|---|---|---|---|
| CLI | `CommandLineInterface` | `src/todo_manager/cli.py` | Präsentation |
| TaskService | `TaskService`, `ITaskRepository`, `IClock`, `IMailer`, `reminder_mail()`, `describe_due_task()` | `src/todo_manager/service.py` | Geschäftslogik |
| Domain | `Task`, `TaskCollection`, `TaskInfo`, `TaskOverview`, `Urgency`, `Priority`, `Status`, `SortKey`, Ausnahmen (inkl. `MailError`), `format_date()`, `parse_date()` | `src/todo_manager/model.py` | Geschäftslogik |
| SmtpMailer *(CR-04)* | `SmtpMailer`, `MailSettings` | `src/todo_manager/mail.py` | Datenzugriff / Infrastruktur |
| JsonTaskRepository | `JsonTaskRepository`, `default_data_path()` | `src/todo_manager/repository.py` | Datenzugriff |
| SystemClock | `SystemClock` | `src/todo_manager/clock.py` | Datenzugriff / Infrastruktur |
| Web *(CR-02)* | `WebInterface`, `Response`, `parse_due()`, `make_server()` | `src/todo_manager/web.py` | Präsentation |
| Web *(CR-02)* | Seitenfunktionen, Design, Benachrichtigung (CR-03) | `src/todo_manager/web_views.py`, `src/todo_manager/static/style.css`, `src/todo_manager/static/erinnerung.js` | Präsentation |
| (Verdrahtung) | `main()` | `src/todo_manager/__main__.py` (Kommandozeile), `src/todo_manager/web_main.py` (Browser) | – |
| (Test-Attrappen) | `InMemoryTaskRepository`, `FixedClock`, `FakeMailer` | `tests/doubles.py` | – |

**Abhängigkeitsrichtung:** `cli` → `service` → `model`; `web` → `service` und `web_views` → `model`; `repository` → `model`; `mail` → `model`; `clock` importiert kein Projektmodul. `JsonTaskRepository` erfüllt `ITaskRepository` strukturell (`Protocol`) und muss `service.py` dafür nicht importieren. `service.py` importiert **weder** `repository.py` **noch** `clock.py` **noch** `mail.py`. Das ist die Abhängigkeitsumkehr aus der Architektur und lässt sich im Code-Review mit einem Blick auf die `import`-Zeilen prüfen. Ebenso importiert kein Modul der Geschäftslogik oder des Datenzugriffs `cli.py` oder `web.py`: Die Präsentation kennt die Logik, nicht umgekehrt.
