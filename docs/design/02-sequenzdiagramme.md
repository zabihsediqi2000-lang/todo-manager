# 2 Sequenzdiagramme

Die Sequenzdiagramme zeigen, wie die Objekte aus dem [Klassendiagramm](01-klassendiagramm.md) für zentrale Use Cases zusammenarbeiten (Prozesssicht im 4+1-Modell).

**Notation (Kursbuch Kap. 2.5):** Oben stehen die beteiligten Objekte (`:Klasse`), darunter ihre Lebenslinien. Ein durchgezogener Pfeil mit gefüllter Spitze ist ein **synchroner Aufruf**: Der Aufrufer wartet. Ein gestrichelter Pfeil ist die **Antwort** bzw. Rückgabe. `alt` zeigt Alternativen mit Bedingung in eckigen Klammern, `loop` eine Wiederholung. Die Überschrift entspricht dem Namen im Rahmen („sd …“).

| Diagramm | Use Case | Warum ausgewählt |
|---|---|---|
| [2.1 sd Aufgabe anlegen](#21-sd-aufgabe-anlegen-uc-01) | UC-01 | Kernfunktion (Must); zeigt Validierung in zwei Schichten und das Speichern |
| [2.2 sd Aufgaben anzeigen](#22-sd-aufgaben-anzeigen-uc-05-mit-uc-07-und-uc-08) | UC-05 mit UC-07/08 | zeigt Filtern, Sortieren und die Überfällig-Prüfung mit der Uhr |
| [2.3 sd Aufgabe löschen](#23-sd-aufgabe-löschen-uc-03) | UC-03 | einzige Aktion, die nicht rückgängig zu machen ist; Dialog mit dem Nutzer |
| [2.4 sd Speichern](#24-sd-speichern-atomares-schreiben) | Teil von UC-01 bis UC-04 | wichtigster Qualitätsmechanismus (NFR-02) |

## 2.1 sd Aufgabe anlegen (UC-01)

```mermaid
sequenceDiagram
    actor N as Nutzer
    participant CLI as :CommandLineInterface
    participant S as :TaskService
    participant R as :JsonTaskRepository
    participant C as :TaskCollection

    N->>CLI: todo neu "Einkaufen" -p hoch -f 18.12.2026
    CLI->>CLI: Priority.from_text("hoch"), _parse_date("18.12.2026")
    alt [Priorität oder Frist nicht lesbar]
        CLI-->>N: Fehlermeldung mit erlaubten Werten bzw. Beispiel, Exit-Code 1
    else [Format in Ordnung]
        CLI->>S: create_task("Einkaufen", "", Priority.HIGH, 2026-12-18)
        S->>S: _validate_title("Einkaufen"), _validate_description("")
        alt [Titel leer/zu lang oder Beschreibung zu lang]
            S-->>CLI: ValidationError
            CLI-->>N: Fehlermeldung, Exit-Code 1 (nichts gespeichert)
        else [gültig]
            S->>R: load()
            R-->>S: collection
            S->>C: issue_id()
            C-->>S: 3
            S->>C: add(Task(3, "Einkaufen", …, Status.OPEN))
            S->>R: save(collection)
            Note over R: atomar, siehe sd Speichern (2.4)
            R-->>S: ok
            S-->>CLI: task
            CLI-->>N: "Aufgabe 3 angelegt.", Exit-Code 0
        end
    end
```

**Bezug zu den Anforderungen:** REQ-10/12 (CLI wandelt um und meldet Formatfehler), REQ-02/06 (Service prüft), REQ-03 (`issue_id`), REQ-05 (Status `OPEN`, Priorität standardmäßig `MEDIUM`), REQ-19 (`save`), REQ-04 (ID ausgeben). Die zwei `alt`-Blöcke entsprechen den Fehlerzweigen im [Aktivitätsdiagramm zu UC-01](../requirements/04-use-cases.md).

## 2.2 sd Aufgaben anzeigen (UC-05 mit UC-07 und UC-08)

```mermaid
sequenceDiagram
    actor N as Nutzer
    participant CLI as :CommandLineInterface
    participant S as :TaskService
    participant R as :JsonTaskRepository
    participant C as :TaskCollection
    participant U as :SystemClock
    participant T as :Task

    N->>CLI: todo liste --status offen --sortieren frist
    CLI->>CLI: Status.from_text("offen"), SortKey("frist")
    CLI->>S: list_tasks(Status.OPEN, None, SortKey.DUE)
    S->>R: load()
    R-->>S: collection
    S->>C: all()
    C-->>S: Aufgaben, aufsteigend nach ID
    S->>S: filtern (Status UND Priorität)
    S->>S: sortieren (Frist aufsteigend, ohne Frist ans Ende, dann ID)
    S->>U: today()
    U-->>S: 2026-12-10
    loop [für jede verbleibende Aufgabe]
        S->>T: is_overdue(2026-12-10)
        T-->>S: true / false
    end
    S-->>CLI: list[TaskListItem]
    alt [Liste leer]
        CLI-->>N: "Keine Aufgaben vorhanden." bzw. "Keine Aufgaben passend zum Filter."
    else [mindestens eine Aufgabe]
        CLI-->>N: Tabelle ID | Titel | Priorität | Frist | Status, überfällige mit "ÜBERFÄLLIG"
    end
```

**Bezug:** REQ-20 (`load`), REQ-16 (Filter mit UND), REQ-17 (erst filtern, dann sortieren), REQ-18 (`is_overdue` mit dem Datum der Uhr), REQ-14/15 (Ausgabe). Im Test ersetzt eine `FixedClock` die `SystemClock`. Das gezeigte Datum 10.12.2026 entspricht AK-10.1.

## 2.3 sd Aufgabe löschen (UC-03)

```mermaid
sequenceDiagram
    actor N as Nutzer
    participant CLI as :CommandLineInterface
    participant S as :TaskService
    participant R as :JsonTaskRepository
    participant C as :TaskCollection

    N->>CLI: todo loeschen 3
    CLI->>S: get_task(3)
    S->>R: load()
    R-->>S: collection
    S->>C: get(3)
    alt [keine Aufgabe mit ID 3]
        C-->>S: TaskNotFoundError
        S-->>CLI: TaskNotFoundError
        CLI-->>N: "Aufgabe mit ID 3 nicht gefunden.", Exit-Code 1
    else [Aufgabe gefunden]
        C-->>S: task
        S-->>CLI: task
        CLI->>N: Aufgabe 3 "Einkaufen" wirklich löschen? (j/n)
        N-->>CLI: Eingabe
        alt [Eingabe = "j"]
            CLI->>S: delete_task(3)
            S->>R: load()
            R-->>S: collection
            S->>C: remove(3)
            S->>R: save(collection)
            R-->>S: ok
            S-->>CLI: ok
            CLI-->>N: "Aufgabe 3 gelöscht.", Exit-Code 0
        else [jede andere Eingabe]
            CLI-->>N: "Löschen abgebrochen.", Exit-Code 0
        end
    end
```

**Bezug:** REQ-08 (unbekannte ID), REQ-09 (Titel anzeigen, nur „j“ löscht), REQ-19 (sofort speichern). Die Rückfrage liegt in der CLI, weil sie Dialog ist (Präsentation). Der Service bleibt ohne Terminal testbar. Dass `delete_task` die Sammlung erneut lädt, ist Absicht: Jeder Service-Aufruf arbeitet mit dem aktuellen Dateistand und hält keinen Zustand zwischen Aufrufen.

## 2.4 sd Speichern (atomares Schreiben)

```mermaid
sequenceDiagram
    participant S as :TaskService
    participant R as :JsonTaskRepository
    participant F as Dateisystem

    S->>R: save(collection)
    R->>R: Inhalt als JSON aufbauen (Datenmodell Version 1)
    R->>F: Ordner ~/.todo-manager anlegen, falls er fehlt
    R->>F: temporäre Datei im selben Ordner schreiben
    R->>F: flush() und os.fsync()
    alt [Fehler beim Schreiben, z. B. Platte voll, Abbruch]
        R->>F: temporäre Datei löschen (falls vorhanden)
        R-->>S: StorageError
        Note over F: tasks.json ist unverändert (alter Stand)
    else [Schreiben erfolgreich]
        R->>F: os.replace(temporäre Datei, tasks.json)
        Note over F: Ersetzen in einem Schritt: alter ODER neuer Stand, nie halb
        R-->>S: ok
    end
```

**Bezug:** NFR-02 und QS-2 ([ADR-002](../architecture/adr/ADR-002-json-datei-mit-atomarem-schreiben.md)). Wird das Programm hart beendet (Stromausfall), bevor `os.replace` läuft, bleibt höchstens eine temporäre Datei liegen. `tasks.json` selbst ist nie halb geschrieben. Die temporäre Datei liegt im selben Ordner, weil `os.replace` nur innerhalb eines Dateisystems atomar ist.
