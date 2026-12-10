# 3 Komponenten, Schnittstellen und Sichten

## 3.1 Komponentendiagramm

![UML-Komponentendiagramm des To-do-Managers](diagramme/komponentendiagramm.svg)

**So liest man das Diagramm (UML-Notation, Kursbuch Kap. 3.4):**

| Element | Bedeutung im Diagramm |
|---|---|
| Rechteck mit «component» und Komponentensymbol | eine austauschbare Einheit mit klarer Aufgabe |
| Kreis am Stiel (**Lollipop**) | **bereitgestellte** Schnittstelle: Die Komponente *bietet* diese Operationen an. `TaskService` stellt `ITaskService` bereit, `JsonTaskRepository` stellt `ITaskRepository` bereit, `SystemClock` stellt `IClock` bereit, `SmtpMailer` stellt `IMailer` bereit (CR-04). |
| Halbkreis (**Socket**) | **benötigte** Schnittstelle: Die Komponente *braucht* diese Operationen. `CLI` und `Web` benötigen `ITaskService`, der `TaskService` benötigt `ITaskRepository`, `IClock` und für die E-Mail-Erinnerung `IMailer`. |
| Lollipop im Socket (**Ball-and-Socket**) | Verbindung (Assembly Connector): benötigte und bereitgestellte Schnittstelle passen zusammen. |
| gestrichelter Pfeil «use» | **Abhängigkeit**, zeigt *vom Abhängigen zum Benutzten*. CLI, Web, TaskService und JsonTaskRepository verwenden die Datentypen der Komponente `Domain`. |
| kleines Quadrat am Rand | **Port**: Übergabepunkt des Subsystems nach außen. Port „Kommandozeile“ und Port „Browser“ (HTTP, nur `127.0.0.1`) zum Nutzer, Port „Datei“ zum Artefakt `tasks.json`. |

**Wichtig – Richtung der Abhängigkeiten:** Kein Pfeil zeigt von der Geschäftslogik auf die Datenzugriffsschicht. Der `TaskService` kennt nur die Schnittstellen `ITaskRepository`, `IClock` und `IMailer`, die **zu seiner eigenen Schicht gehören**. Die Datenzugriffsschicht setzt sie um (Abhängigkeitsumkehr, [ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md)).

### Verantwortlichkeiten

| Komponente | Schicht | Verantwortlich für | Nicht verantwortlich für | Anforderungen |
|---|---|---|---|---|
| **CLI** | Präsentation | Befehle und Optionen einlesen (`argparse`), Text in Datentypen umwandeln (Datum, Priorität, Status), Löschbestätigung abfragen, Tabelle und Meldungen ausgeben, Hilfe (`--help`) | Geschäftsregeln, Dateizugriff | REQ-04, 08, 09, 14, 15, 18 (Darstellung), 21, NFR-03, NFR-04 |
| **Web** *(CR-02)* | Präsentation | HTTP-Anfragen annehmen (nur `127.0.0.1`), Formularwerte in Datentypen umwandeln (Datum, Priorität, Status), HTML-Seiten erzeugen, Löschrückfrage als eigene Seite, Schutz gegen fremde Webseiten ([ADR-006](adr/ADR-006-weboberflaeche-mit-http-server.md)) | Geschäftsregeln, Dateizugriff | REQ-22 und dieselben wie CLI; NFR-03, NFR-04, NFR-05 |
| **TaskService** | Geschäftslogik | Abläufe der Use Cases: ID-Vergabe anstoßen, Standardwerte, Ändern, Löschen, Status wechseln, Filtern, Sortieren, Überfällig-Prüfung, Speichern nach jeder Änderung anstoßen | Text-Ein-/Ausgabe, Dateiformat | REQ-01–03, 05–07, 10–13, 16–19 |
| **Domain** | Geschäftslogik | Datentypen `Task`, `Priority`, `Status` und die Ausnahmen `ValidationError`, `TaskNotFoundError`; die Regeln einer gültigen Aufgabe (Titel, Beschreibung) als Invarianten von `Task` | Ein-/Ausgabe, Speicherung | Glossar, REQ-02, REQ-06 |
| **JsonTaskRepository** | Datenzugriff | Datei lesen, in Datentypen umwandeln, atomar schreiben, fehlende Datei als „leer“ behandeln | Geschäftsregeln | REQ-19, REQ-20, NFR-02 |
| **SystemClock** | Datenzugriff / Infrastruktur | aktuelles Datum der Systemuhr liefern | – | REQ-18 (über IClock), A-03 |
| **SmtpMailer** *(CR-04)* | Datenzugriff / Infrastruktur | Mail-Einstellungen aus Umgebungsvariablen lesen, E-Mail verschlüsselt über `smtplib` senden, Fehler in `MailError` übersetzen ([ADR-008](adr/ADR-008-e-mail-mit-smtplib.md)) | Inhalt der E-Mail, Auswahl der fälligen Aufgaben | REQ-27, REQ-28 (über IMailer), NFR-05 |

## 3.2 Schnittstellen

`ITaskRepository` und `IClock` werden in Python als `typing.Protocol` umgesetzt (strukturelle Typisierung: Jede Klasse mit den passenden Methoden erfüllt die Schnittstelle, auch eine Test-Attrappe). `ITaskService` ist die Komponentenschnittstelle des `TaskService`, also seine öffentlichen Operationen. Ein eigenes `Protocol` dafür gibt es nicht, weil es nur eine Implementierung gibt (KISS, siehe [Detailentwurf](../design/04-entwurfsprinzipien-und-muster.md#3-kiss-und-yagni-bewusst-weggelassen)). Die genaue Klassenstruktur steht im [Detailentwurf](../design/01-klassendiagramm.md).

### ITaskService – bereitgestellt von TaskService, benötigt von CLI und Web

| Operation | Ergebnis | Fehler | Anforderungen |
|---|---|---|---|
| `create_task(title, description="", priority=Priority.MEDIUM, due=None)` | neue `Task` mit vergebener ID, Status „offen“ | `ValidationError` (Titel leer/zu lang, Beschreibung zu lang) | REQ-01–06 |
| `get_task(task_id)` | die `Task` | `TaskNotFoundError` | REQ-08 |
| `get_task_info(task_id)` | die `Task` + Kennzeichen *überfällig* (für die Detailanzeige) | `TaskNotFoundError` | REQ-08, REQ-21 |
| `update_task(task_id, *, title=None, description=None, priority=None, due=None, clear_due=False)` | geänderte `Task`; nur übergebene Felder ändern sich | `TaskNotFoundError`, `ValidationError` | REQ-07, 08, 10–13 |
| `change_status(task_id, status)` | geänderte `Task` | `TaskNotFoundError` | REQ-13 |
| `delete_task(task_id)` | – | `TaskNotFoundError` | REQ-09 |
| `list_tasks(status=None, priority=None, sort_by=None)` | Liste von Einträgen (`Task` + Kennzeichen *überfällig*), erst gefiltert, dann sortiert | – | REQ-14, 16–18 |

Die **Löschbestätigung** (REQ-09) ist Dialog und gehört deshalb in die Präsentation: in der CLI die Eingabe „j“, im Web die Rückfrageseite mit „Ja, löschen“. `delete_task` wird erst nach der Bestätigung aufgerufen. Beide Oberflächen rufen **dieselben** Operationen auf; deshalb gelten alle Regeln in beiden gleich, ohne doppelt programmiert zu sein.

### ITaskRepository – bereitgestellt von JsonTaskRepository, benötigt von TaskService

| Operation | Ergebnis | Zusicherung |
|---|---|---|
| `load()` | eine `TaskCollection` mit den gespeicherten Aufgaben und der nächsten freien ID; leer (nächste ID = 1), wenn keine Datei existiert | Liest nur, verändert nichts (REQ-20) |
| `save(collection)` | – | **atomar**: Entweder ist danach der neue Stand vollständig gespeichert oder der alte Stand unverändert (NFR-02, [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md)) |

Die nächste freie ID wird mitgespeichert, damit IDs gelöschter Aufgaben nie erneut vergeben werden (Glossar: „ID wird nie wiederverwendet“, REQ-03).

### IClock – bereitgestellt von SystemClock, benötigt von TaskService

| Operation | Ergebnis |
|---|---|
| `today()` | das aktuelle Datum (`datetime.date`) |

Im Test wird eine `FixedClock` übergeben, die ein festes Datum liefert, z. B. den 10.12.2026 für AK-10.1. So sind Überfällig-Tests unabhängig vom echten Datum (QS-1).

### IMailer – bereitgestellt von SmtpMailer, benötigt von TaskService *(CR-04)*

| Operation | Ergebnis |
|---|---|
| `recipient` | Adresse, an die die E-Mail geht (für die Meldung in der CLI) |
| `send(subject, body)` | sendet die E-Mail verschlüsselt; wirft `MailError` mit Ursache, nie mit Passwort |

Der `TaskService` bekommt den Mailer nur beim Aufruf von `send_reminder(mailer)`, nicht im Konstruktor: Alle anderen Abläufe brauchen ihn nicht, und fehlende Mail-Einstellungen sollen keinen anderen Befehl stören. Im Test wird `FakeMailer` übergeben; keine echte E-Mail ([ADR-008](adr/ADR-008-e-mail-mit-smtplib.md)).

### Fehlerbehandlung über Schichtgrenzen

| Fehler | Entsteht in | Wird behandelt in | Ausgabe / Verhalten |
|---|---|---|---|
| Formatfehler (z. B. Datum „31.02.2026“, Priorität „dringend“) | CLI bzw. Web beim Umwandeln | CLI bzw. Web | Meldung mit erlaubten Werten bzw. Beispiel (NFR-04); CLI: Exit-Code ≠ 0; Web: Formular erneut mit Meldung und den eingegebenen Werten (Status 400) |
| `ValidationError` (Geschäftsregel verletzt) | Domain (`Task`), ausgelöst über den TaskService | CLI bzw. Web | Meldungstext des Fehlers, nichts gespeichert |
| `TaskNotFoundError` | Domain (`TaskCollection`), ausgelöst über den TaskService | CLI bzw. Web | „Aufgabe mit ID ‹ID› nicht gefunden.“ (REQ-08); Web: Fehlerseite mit Status 404 |
| Datei unlesbar / beschädigt | JsonTaskRepository | CLI bzw. Web | verständliche Meldung mit Dateipfad; Datei wird **nicht** überschrieben; Web: Status 500 |
| `MailError` *(CR-04)* | SmtpMailer (`MailSettings.from_env`, `send`) | CLI | Ursache, z. B. fehlende Variablen oder abgelehnte Anmeldung, ohne Passwort (REQ-28); Exit-Code 1 |

Grundsatz: Fehler werden dort **erkannt**, wo das Wissen liegt, und **in der Präsentation** an je einer Stelle in Text für den Nutzer übersetzt (`CommandLineInterface.run` bzw. `WebInterface.handle`).

## 3.3 Abbildung auf den Quellcode (Implementierungssicht)

```text
src/todo_manager/
├── __init__.py
├── __main__.py      # Einstiegspunkt: python -m todo_manager; verdrahtet die Komponenten
├── cli.py           # CLI                 (Präsentation)
├── web.py           # Web: WebInterface, make_server (Präsentation, CR-02)
├── web_views.py     # Web: HTML-Seiten    (Präsentation, CR-02)
├── web_main.py      # Einstiegspunkt todo-web; verdrahtet die Komponenten
├── static/style.css # Design der Weboberfläche
├── static/erinnerung.js # Systembenachrichtigung im Browser (CR-03)
├── service.py       # TaskService, ITaskRepository, IClock, IMailer (Geschäftslogik)
├── model.py         # Domain: Task, TaskCollection, Priority, Status, Ausnahmen
├── repository.py    # JsonTaskRepository  (Datenzugriff)
├── clock.py         # SystemClock         (Datenzugriff / Infrastruktur)
└── mail.py          # SmtpMailer, MailSettings (Datenzugriff / Infrastruktur, CR-04)
tests/
├── doubles.py       # Attrappen: InMemoryTaskRepository, FixedClock, FakeMailer
├── unit/            # Tests je Modul
└── integration/     # Tests über alle Schichten mit temporärer Datei
```

**Verdrahtung (Composition Root):** Nur `main()` in `__main__.py` (Kommandozeile) und `main()` in `web_main.py` (Browser) erzeugen die konkreten Objekte und stecken sie zusammen ([Detailentwurf 1.3](../design/01-klassendiagramm.md#präsentation-clipy-und-einstiegspunkt-__main__py)):

```python
service = TaskService(JsonTaskRepository(default_data_path()), SystemClock())
cli = CommandLineInterface(
    service, input, sys.stdout, sys.stderr,
    mailer_factory=lambda: SmtpMailer(MailSettings.from_env(os.environ)),  # CR-04
)
return cli.run(argv)
```

In `web_main.py` entsprechend `WebInterface(service)` und `make_server(...)` statt der CLI.

Alle anderen Module kennen nur Schnittstellen. Das ist der Ort, an dem in QS-3 ein `SqliteTaskRepository` eingesetzt würde.

## 3.4 Verteilungssicht

![UML-Verteilungsdiagramm des To-do-Managers](diagramme/verteilungsdiagramm.svg)

| Knoten / Artefakt | Beschreibung |
|---|---|
| «device» Rechner des Nutzers | Laptop/PC mit Windows 11 oder Ubuntu 24.04 (NFR-08) |
| «execution environment» Python 3.12 | Interpreter (RB-01); keine weiteren Laufzeit-Bibliotheken |
| «artifact» todo_manager | das Python-Paket, gestartet mit `todo-web` (Browser) oder `todo` (Kommandozeile) |
| «execution environment» Webbrowser *(CR-02)* | beliebiger aktueller Browser auf demselben Rechner; verbindet sich per HTTP mit `127.0.0.1:8000` |
| «execution environment» Dateisystem | lokales Dateisystem des Rechners |
| «artifact» tasks.json | Datendatei, Standardpfad `~/.todo-manager/tasks.json`, änderbar über die Umgebungsvariable `TODO_MANAGER_FILE` |

Es gibt **genau einen Knoten** und **keine Verbindung zu anderen Rechnern** (NFR-05, QS-4). Browser und Server sprechen über die Loopback-Adresse `127.0.0.1`; dieser Verkehr verlässt den Rechner nicht. Verteilungsstrategie: lokale Installation aus dem Git-Repository; kein Server, keine Cloud ([ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md)).

## 3.5 4+1-Sichten im Überblick

Kruchtens 4+1-Modell (Kursbuch Kap. 3.4) beschreibt eine Architektur aus fünf Blickwinkeln. Hier steht, wo jede Sicht dokumentiert ist:

| Sicht | Frage | Wo dokumentiert |
|---|---|---|
| **Logische Sicht** | Welche Bausteine mit welchen Aufgaben? | Komponentendiagramm und Verantwortlichkeiten (3.1), Schnittstellen (3.2); Klassendiagramm im Detailentwurf |
| **Prozesssicht** | Was läuft zur Laufzeit wie ab? | Abschnitt 3.6; Sequenzdiagramme im Detailentwurf |
| **Implementierungssicht** | Wie ist der Code organisiert? | Abschnitt 3.3 |
| **Verteilungssicht** | Wo läuft die Software? | Abschnitt 3.4 |
| **+1 Szenarien** | Trägt die Architektur die Use Cases? | ADD-Schritt 7 in [01](01-architekturtreiber-und-add.md#schritt-7--use-cases-prüfen) (UC-01, UC-05, Fehlerfall UC-02) |

## 3.6 Prozesssicht

- **Kommandozeile – ein Befehl = ein Prozess:** Jeder Aufruf (z. B. `todo neu "Einkaufen"`) startet einen Python-Prozess. Er lädt die Datei, führt **einen** Befehl aus, speichert bei Änderungen und beendet sich.
- **Weboberfläche – ein Serverprozess:** `todo-web` läuft, bis der Nutzer ihn mit Strg+C beendet. Jede Anfrage lädt die Datei neu, führt **eine** Aktion aus und speichert bei Änderungen. Zwischen Anfragen hält der Server keinen Zustand.
- **Keine Nebenläufigkeit in der Fachlogik:** Geschäftslogik und Datenzugriff laufen immer nacheinander. Der Webserver nimmt Verbindungen zwar in eigenen Threads an, damit eine leere Verbindung des Browsers ihn nicht blockiert (#49); die Bearbeitung jeder Anfrage ist aber durch eine Sperre geschützt und läuft eine nach der anderen ([ADR-006](adr/ADR-006-weboberflaeche-mit-http-server.md), Nachtrag). Der Ablauf bleibt damit sequentiell, nachvollziehbar und testbar.
- **Bekanntes Risiko:** Ändern zwei Prozesse (zwei Terminals oder Terminal und Browser) **gleichzeitig** dieselbe Datei, gewinnt der zuletzt gespeicherte Stand („last write wins“). Wegen A-01 (ein Nutzer pro Rechner) wird das bewusst in Kauf genommen. Durch das atomare Schreiben entsteht dabei trotzdem **keine beschädigte** Datei.
