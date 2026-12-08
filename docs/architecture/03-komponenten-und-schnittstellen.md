# 3 Komponenten, Schnittstellen und Sichten

## 3.1 Komponentendiagramm

![UML-Komponentendiagramm des To-do-Managers](diagramme/komponentendiagramm.svg)

**So liest man das Diagramm (UML-Notation, Kursbuch Kap. 3.4):**

| Element | Bedeutung im Diagramm |
|---|---|
| Rechteck mit «component» und Komponentensymbol | eine austauschbare Einheit mit klarer Aufgabe |
| Kreis am Stiel (**Lollipop**) | **bereitgestellte** Schnittstelle: Die Komponente *bietet* diese Operationen an. `TaskService` stellt `ITaskService` bereit, `JsonTaskRepository` stellt `ITaskRepository` bereit, `SystemClock` stellt `IClock` bereit. |
| Halbkreis (**Socket**) | **benötigte** Schnittstelle: Die Komponente *braucht* diese Operationen. Die `CLI` benötigt `ITaskService`, der `TaskService` benötigt `ITaskRepository` und `IClock`. |
| Lollipop im Socket (**Ball-and-Socket**) | Verbindung (Assembly Connector): benötigte und bereitgestellte Schnittstelle passen zusammen. |
| gestrichelter Pfeil «use» | **Abhängigkeit**, zeigt *vom Abhängigen zum Benutzten*. CLI, TaskService und JsonTaskRepository verwenden die Datentypen der Komponente `Domain`. |
| kleines Quadrat am Rand | **Port**: Übergabepunkt des Subsystems nach außen. Port „Kommandozeile“ zum Nutzer, Port „Datei“ zum Artefakt `tasks.json`. |

**Wichtig – Richtung der Abhängigkeiten:** Kein Pfeil zeigt von der Geschäftslogik auf die Datenzugriffsschicht. Der `TaskService` kennt nur die Schnittstellen `ITaskRepository` und `IClock`, die **zu seiner eigenen Schicht gehören**. Die Datenzugriffsschicht setzt sie um (Abhängigkeitsumkehr, [ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md)).

### Verantwortlichkeiten

| Komponente | Schicht | Verantwortlich für | Nicht verantwortlich für | Anforderungen |
|---|---|---|---|---|
| **CLI** | Präsentation | Befehle und Optionen einlesen (`argparse`), Text in Datentypen umwandeln (Datum, Priorität, Status), Löschbestätigung abfragen, Tabelle und Meldungen ausgeben, Hilfe (`--help`) | Geschäftsregeln, Dateizugriff | REQ-04, 08, 09, 14, 15, 18 (Darstellung), 21, NFR-03, NFR-04 |
| **TaskService** | Geschäftslogik | Abläufe der Use Cases: ID-Vergabe anstoßen, Standardwerte, Ändern, Löschen, Status wechseln, Filtern, Sortieren, Überfällig-Prüfung, Speichern nach jeder Änderung anstoßen | Text-Ein-/Ausgabe, Dateiformat | REQ-01–03, 05–07, 10–13, 16–19 |
| **Domain** | Geschäftslogik | Datentypen `Task`, `Priority`, `Status` und die Ausnahmen `ValidationError`, `TaskNotFoundError`; die Regeln einer gültigen Aufgabe (Titel, Beschreibung) als Invarianten von `Task` | Ein-/Ausgabe, Speicherung | Glossar, REQ-02, REQ-06 |
| **JsonTaskRepository** | Datenzugriff | Datei lesen, in Datentypen umwandeln, atomar schreiben, fehlende Datei als „leer“ behandeln | Geschäftsregeln | REQ-19, REQ-20, NFR-02 |
| **SystemClock** | Datenzugriff / Infrastruktur | aktuelles Datum der Systemuhr liefern | – | REQ-18 (über IClock), A-03 |

## 3.2 Schnittstellen

`ITaskRepository` und `IClock` werden in Python als `typing.Protocol` umgesetzt (strukturelle Typisierung: Jede Klasse mit den passenden Methoden erfüllt die Schnittstelle, auch eine Test-Attrappe). `ITaskService` ist die Komponentenschnittstelle des `TaskService`, also seine öffentlichen Operationen. Ein eigenes `Protocol` dafür gibt es nicht, weil es nur eine Implementierung gibt (KISS, siehe [Detailentwurf](../design/04-entwurfsprinzipien-und-muster.md#3-kiss-und-yagni-bewusst-weggelassen)). Die genaue Klassenstruktur steht im [Detailentwurf](../design/01-klassendiagramm.md).

### ITaskService – bereitgestellt von TaskService, benötigt von CLI

| Operation | Ergebnis | Fehler | Anforderungen |
|---|---|---|---|
| `create_task(title, description="", priority=Priority.MEDIUM, due=None)` | neue `Task` mit vergebener ID, Status „offen“ | `ValidationError` (Titel leer/zu lang, Beschreibung zu lang) | REQ-01–06 |
| `get_task(task_id)` | die `Task` | `TaskNotFoundError` | REQ-08 |
| `get_task_info(task_id)` | die `Task` + Kennzeichen *überfällig* (für die Detailanzeige) | `TaskNotFoundError` | REQ-08, REQ-21 |
| `update_task(task_id, *, title=None, description=None, priority=None, due=None, clear_due=False)` | geänderte `Task`; nur übergebene Felder ändern sich | `TaskNotFoundError`, `ValidationError` | REQ-07, 08, 10–13 |
| `change_status(task_id, status)` | geänderte `Task` | `TaskNotFoundError` | REQ-13 |
| `delete_task(task_id)` | – | `TaskNotFoundError` | REQ-09 |
| `list_tasks(status=None, priority=None, sort_by=None)` | Liste von Einträgen (`Task` + Kennzeichen *überfällig*), erst gefiltert, dann sortiert | – | REQ-14, 16–18 |

Die **Löschbestätigung** („j“, REQ-09) ist Dialog und gehört deshalb in die CLI. `delete_task` wird erst nach der Bestätigung aufgerufen.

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

### Fehlerbehandlung über Schichtgrenzen

| Fehler | Entsteht in | Wird behandelt in | Ausgabe / Verhalten |
|---|---|---|---|
| Formatfehler (z. B. Datum „31.02.2026“, Priorität „dringend“) | CLI beim Umwandeln | CLI | Meldung mit erlaubten Werten bzw. Beispiel (NFR-04), Exit-Code ≠ 0 |
| `ValidationError` (Geschäftsregel verletzt) | Domain (`Task`), ausgelöst über den TaskService | CLI | Meldungstext des Fehlers, Exit-Code ≠ 0, nichts gespeichert |
| `TaskNotFoundError` | Domain (`TaskCollection`), ausgelöst über den TaskService | CLI | „Aufgabe mit ID ‹ID› nicht gefunden.“ (REQ-08) |
| Datei unlesbar / beschädigt | JsonTaskRepository | CLI | verständliche Meldung mit Dateipfad; Datei wird **nicht** überschrieben |

Grundsatz: Fehler werden dort **erkannt**, wo das Wissen liegt, und **an einer Stelle** (CLI) in Text für den Nutzer übersetzt.

## 3.3 Abbildung auf den Quellcode (Implementierungssicht)

```text
src/todo_manager/
├── __init__.py
├── __main__.py      # Einstiegspunkt: python -m todo_manager; verdrahtet die Komponenten
├── cli.py           # CLI                 (Präsentation)
├── service.py       # TaskService, ITaskRepository, IClock   (Geschäftslogik)
├── model.py         # Domain: Task, TaskCollection, Priority, Status, Ausnahmen
├── repository.py    # JsonTaskRepository  (Datenzugriff)
└── clock.py         # SystemClock         (Datenzugriff / Infrastruktur)
tests/
├── doubles.py       # Attrappen für Repository und Uhr (InMemoryTaskRepository, FixedClock)
├── unit/            # Tests je Modul
└── integration/     # Tests über alle Schichten mit temporärer Datei
```

**Verdrahtung (Composition Root):** Nur `main()` in `__main__.py` erzeugt die konkreten Objekte und steckt sie zusammen ([Detailentwurf 1.3](../design/01-klassendiagramm.md#präsentation-clipy-und-einstiegspunkt-__main__py)):

```python
service = TaskService(JsonTaskRepository(default_data_path()), SystemClock())
cli = CommandLineInterface(service, input, sys.stdout, sys.stderr)
return cli.run(argv)
```

Alle anderen Module kennen nur Schnittstellen. Das ist der Ort, an dem in QS-3 ein `SqliteTaskRepository` eingesetzt würde.

## 3.4 Verteilungssicht

![UML-Verteilungsdiagramm des To-do-Managers](diagramme/verteilungsdiagramm.svg)

| Knoten / Artefakt | Beschreibung |
|---|---|
| «device» Rechner des Nutzers | Laptop/PC mit Windows 11 oder Ubuntu 24.04 (NFR-08) |
| «execution environment» Python 3.12 | Interpreter (RB-01); keine weiteren Laufzeit-Bibliotheken |
| «artifact» todo_manager | das Python-Paket, gestartet mit `python -m todo_manager` |
| «execution environment» Dateisystem | lokales Dateisystem des Rechners |
| «artifact» tasks.json | Datendatei, Standardpfad `~/.todo-manager/tasks.json`, änderbar über die Umgebungsvariable `TODO_MANAGER_FILE` |

Es gibt **genau einen Knoten** und **keine Netzwerkverbindung** (NFR-05, QS-4). Verteilungsstrategie: lokale Installation aus dem Git-Repository; kein Server, keine Cloud ([ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md)).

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

- **Ein Befehl = ein Prozess:** Jeder Aufruf (z. B. `python -m todo_manager add "Einkaufen"`) startet einen Python-Prozess. Er lädt die Datei, führt **einen** Befehl aus, speichert bei Änderungen und beendet sich.
- **Keine Nebenläufigkeit:** Es gibt keine Threads und keine Hintergrundprozesse. Der Ablauf ist vollständig sequentiell und damit gut nachvollziehbar und testbar.
- **Bekanntes Risiko:** Ändern zwei Terminals **gleichzeitig** dieselbe Datei, gewinnt der zuletzt gespeicherte Stand („last write wins“). Wegen A-01 (ein Nutzer pro Rechner) wird das bewusst in Kauf genommen. Durch das atomare Schreiben entsteht dabei trotzdem **keine beschädigte** Datei.
