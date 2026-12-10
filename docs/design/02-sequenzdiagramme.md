# 2 Sequenz- und Zustandsdiagramme

Die Sequenzdiagramme zeigen, wie die Objekte aus dem [Klassendiagramm](01-klassendiagramm.md) für zentrale Use Cases zusammenarbeiten (Prozesssicht im 4+1-Modell).

**Notation (Kursbuch Kap. 2.5):** Oben stehen die beteiligten Objekte (`:Klasse`), darunter ihre Lebenslinien. Ein durchgezogener Pfeil mit gefüllter Spitze ist ein **synchroner Aufruf**: Der Aufrufer wartet. Ein gestrichelter Pfeil ist die **Antwort** bzw. Rückgabe. `alt` zeigt Alternativen mit Bedingung in eckigen Klammern, `loop` eine Wiederholung. Die Überschrift entspricht dem Namen im Rahmen („sd …“).

| Diagramm | Use Case | Warum ausgewählt |
|---|---|---|
| [2.1 sd Aufgabe anlegen](#21-sd-aufgabe-anlegen-uc-01) | UC-01 | Kernfunktion (Must); zeigt die Prüfung in zwei Stufen (Format in der CLI, Regeln in der Domain) und das Speichern |
| [2.2 sd Aufgaben anzeigen](#22-sd-aufgaben-anzeigen-uc-05-mit-uc-07-und-uc-08) | UC-05 mit UC-07/08 | zeigt Filtern, Sortieren und die Überfällig-Prüfung mit der Uhr |
| [2.3 sd Aufgabe löschen](#23-sd-aufgabe-löschen-uc-03) | UC-03 | einzige Aktion, die nicht rückgängig zu machen ist; Dialog mit dem Nutzer |
| [2.4 sd Speichern](#24-sd-speichern-atomares-schreiben) | Teil von UC-01 bis UC-04 | wichtigster Qualitätsmechanismus (NFR-02) |
| [2.5 Zustandsdiagramm Status](#25-zustandsdiagramm-status-einer-aufgabe) | UC-01, UC-03, UC-04 | Lebenszyklus einer Aufgabe; macht REQ-13 (jeder Wechsel erlaubt) sichtbar |
| [2.6 sd Aufgabe anlegen im Browser](#26-sd-aufgabe-anlegen-im-browser-uc-01-cr-02) | UC-01 über die Weboberfläche | zeigt, dass Web denselben `TaskService` aufruft wie die CLI, dazu Schutz vor fremden Seiten und Post/Redirect/Get (CR-02) |

## 2.1 sd Aufgabe anlegen (UC-01)

```mermaid
sequenceDiagram
    actor N as Nutzer
    participant CLI as :CommandLineInterface
    participant S as :TaskService
    participant R as :JsonTaskRepository
    participant C as :TaskCollection
    participant T as :Task

    N->>CLI: todo neu "Einkaufen" -p hoch -f 18.12.2026
    CLI->>CLI: Priority.from_text("hoch"), _parse_date("18.12.2026")
    alt Priorität oder Frist nicht lesbar
        CLI-->>N: Fehlermeldung mit erlaubten Werten bzw. Beispiel, Exit-Code 1
    else Format in Ordnung
        CLI->>S: create_task("Einkaufen", "", Priority.HIGH, 2026-12-18)
        S->>R: load()
        R-->>S: collection
        S->>C: issue_id()
        C-->>S: 3
        S->>T: Task(3, "Einkaufen", "", HIGH, 2026-12-18, OPEN)
        Note over T: prüft Invarianten (Titel, Beschreibung)
        alt Titel leer/zu lang oder Beschreibung zu lang
            T-->>S: ValidationError
            S-->>CLI: ValidationError
            CLI-->>N: Fehlermeldung, Exit-Code 1 (nichts gespeichert)
        else gültig
            T-->>S: task
            S->>C: add(task)
            S->>R: save(collection)
            Note over R: atomar, siehe sd Speichern (2.4)
            R-->>S: ok
            S-->>CLI: task
            CLI-->>N: "Aufgabe 3 angelegt.", Exit-Code 0
        end
    end
```

**Bezug zu den Anforderungen:** REQ-10/12 (CLI wandelt um und meldet Formatfehler), REQ-02/06 (`Task` prüft beim Erzeugen; der Service trimmt vorher den Titel), REQ-03 (`issue_id`; bei einem Fehler wird die geänderte Sammlung nicht gespeichert, der Zähler also nicht dauerhaft erhöht), REQ-05 (Status `OPEN`, Priorität standardmäßig `MEDIUM`), REQ-19 (`save`), REQ-04 (ID ausgeben). Die zwei `alt`-Blöcke entsprechen den Fehlerzweigen im [Aktivitätsdiagramm zu UC-01](../requirements/04-use-cases.md).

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
    loop für jede verbleibende Aufgabe
        S->>T: is_overdue(2026-12-10)
        T-->>S: true / false
    end
    S-->>CLI: list[TaskInfo]
    alt Liste leer
        CLI-->>N: "Keine Aufgaben vorhanden." bzw. "Keine Aufgaben passend zum Filter."
    else mindestens eine Aufgabe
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
    alt keine Aufgabe mit ID 3
        C-->>S: TaskNotFoundError
        S-->>CLI: TaskNotFoundError
        CLI-->>N: "Aufgabe mit ID 3 nicht gefunden.", Exit-Code 1
    else Aufgabe gefunden
        C-->>S: task
        S-->>CLI: task
        CLI->>N: Aufgabe 3 "Einkaufen" wirklich löschen? (j/n)
        N-->>CLI: Eingabe
        alt Eingabe = "j"
            CLI->>S: delete_task(3)
            S->>R: load()
            R-->>S: collection
            S->>C: remove(3)
            S->>R: save(collection)
            R-->>S: ok
            S-->>CLI: ok
            CLI-->>N: "Aufgabe 3 gelöscht.", Exit-Code 0
        else jede andere Eingabe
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
    alt Fehler beim Schreiben, z. B. Platte voll, Abbruch
        R->>F: temporäre Datei löschen (falls vorhanden)
        R-->>S: StorageError
        Note over F: tasks.json ist unverändert (alter Stand)
    else Schreiben erfolgreich
        R->>F: os.replace(temporäre Datei, tasks.json)
        Note over F: Ersetzen in einem Schritt: alter ODER neuer Stand, nie halb
        R-->>S: ok
    end
```

**Bezug:** NFR-02 und QS-2 ([ADR-002](../architecture/adr/ADR-002-json-datei-mit-atomarem-schreiben.md)). Wird das Programm hart beendet (Stromausfall), bevor `os.replace` läuft, bleibt höchstens eine temporäre Datei liegen. `tasks.json` selbst ist nie halb geschrieben. Die temporäre Datei liegt im selben Ordner, weil `os.replace` nur innerhalb eines Dateisystems atomar ist.

## 2.5 Zustandsdiagramm: Status einer Aufgabe

Ergänzend zu den Sequenzdiagrammen zeigt ein UML-Zustandsdiagramm den Lebenszyklus einer Aufgabe. Zustände sind die Werte von `Status`; Übergänge sind die Befehle, die den Status ändern.

```mermaid
stateDiagram-v2
    [*] --> offen : neu (UC-01)
    offen --> in_Bearbeitung : status ID "in Bearbeitung"
    offen --> erledigt : status ID erledigt
    in_Bearbeitung --> erledigt : status ID erledigt
    in_Bearbeitung --> offen : status ID offen
    erledigt --> offen : status ID offen
    erledigt --> in_Bearbeitung : status ID "in Bearbeitung"
    offen --> [*] : loeschen + "j" (UC-03)
    in_Bearbeitung --> [*] : loeschen + "j"
    erledigt --> [*] : loeschen + "j"
    in_Bearbeitung : in Bearbeitung
```

| Regel | Quelle |
|---|---|
| Jede neue Aufgabe beginnt im Zustand **offen**. | REQ-05 |
| Von jedem Zustand ist jeder andere erreichbar, auch zurück von **erledigt** (Wiederöffnen). Das Setzen des bereits aktuellen Status ist erlaubt und ändert nichts. | REQ-13, AK-06.3 |
| Gelöscht werden kann in jedem Zustand, nur nach Bestätigung (CLI: „j“, Web: „Ja, löschen“). | REQ-09 |
| „Überfällig“ ist **kein** eigener Zustand, sondern wird bei jeder Anzeige aus Frist, Status und aktuellem Datum berechnet (`Task.is_overdue`). Deshalb wird es nicht gespeichert und kann nicht veralten. | REQ-18, Glossar |

## 2.6 sd Aufgabe anlegen im Browser (UC-01, CR-02)

```mermaid
sequenceDiagram
    actor N as Nutzer
    participant B as Webbrowser
    participant H as :Handler
    participant W as :WebInterface
    participant S as :TaskService

    N->>B: Formular ausfüllen, „Anlegen“ klicken
    B->>H: POST /aufgaben (titel, prioritaet, frist)
    H->>H: Host und Origin prüfen, Größe ≤ 64 KB
    alt fremde Seite oder zu groß
        H-->>B: 403 bzw. 413 mit Fehlerseite (nichts gespeichert)
    else Anfrage in Ordnung
        H->>W: handle("POST", "/aufgaben", form)
        W->>W: Priority.from_text(...), parse_due(...)
        W->>S: create_task("Einkaufen", "", Priority.HIGH, 2026-12-18)
        Note over S: weiter wie in sd Aufgabe anlegen (2.1): laden, ID, Task prüfen, speichern
        alt ValidationError (Format oder Regel)
            S-->>W: ValidationError
            W-->>H: Response 400: Liste mit Meldung und eingegebenen Werten
            H-->>B: 400
        else gültig
            S-->>W: task (ID 3)
            W-->>H: Response 303, Location: /?erfolg=angelegt&id=3
            H-->>B: 303
            B->>H: GET /?erfolg=angelegt&id=3
            H->>W: handle("GET", "/?erfolg=angelegt&id=3")
            W->>S: list_tasks(None, None, None)
            S-->>W: list[TaskInfo]
            W->>S: get_overview()
            S-->>W: TaskOverview (Kennzahlen, fällige Aufgaben, CR-03)
            W-->>H: Response 200: Liste mit „Aufgabe 3 angelegt.“
            H-->>B: 200
            B-->>N: Seite anzeigen
        end
    end
```

**Bezug:** REQ-22 (Bedienung im Browser), NFR-05 (nur eigene Seite, [ADR-006](../architecture/adr/ADR-006-weboberflaeche-mit-http-server.md)) sowie dieselben REQs wie in 2.1. Der Vergleich mit 2.1 zeigt den Nutzen der Schichten: Ab dem Aufruf `create_task` ist der Ablauf **identisch**; nur Eingabe und Ausgabe unterscheiden sich. Der `Handler` übersetzt nur zwischen HTTP und `WebInterface`. Darum lässt sich `WebInterface.handle` ohne Server testen. Die Weiterleitung (303) verhindert, dass „Neu laden“ die Aufgabe ein zweites Mal anlegt.

## 2.7 sd Erinnerung per E-Mail (UC-10, CR-04)

```mermaid
sequenceDiagram
    actor N as Nutzer / Aufgabenplanung
    participant M as main()
    participant C as :CommandLineInterface
    participant S as :TaskService
    participant R as :ITaskRepository
    participant U as :IClock
    participant X as :SmtpMailer
    participant MS as Mailserver

    N->>M: todo erinnern --mail
    M->>C: run(["erinnern", "--mail"])
    C->>M: mailer_factory()
    M->>M: MailSettings.from_env(os.environ)
    alt Einstellung fehlt
        M-->>C: MailError („Mail-Einstellungen fehlen: TODO_MAIL_PASSWORT …“)
        C-->>N: Meldung auf stderr, Exit-Code 1 (keine Verbindung)
    else Einstellungen vollständig
        M-->>C: mailer
        C->>S: send_reminder(mailer)
        S->>R: load()
        R-->>S: TaskCollection
        S->>U: today()
        U-->>S: 2026-12-10
        S->>S: get_overview(): TaskInfo.of(...) je Aufgabe, zählen
        alt nichts fällig
            S-->>C: TaskOverview (due = 0)
            C-->>N: „Keine fälligen Aufgaben. Es wurde keine E-Mail gesendet.“
        else mindestens eine Aufgabe fällig
            S->>S: reminder_mail(overview): Betreff, Text (Titel, Art, Frist)
            S->>X: send(subject, body)
            X->>MS: Verbindung, STARTTLS bzw. SSL, Anmeldung, Nachricht
            alt Server lehnt ab oder nicht erreichbar
                MS-->>X: Fehler
                X-->>S: MailError (ohne Passwort)
                S-->>C: MailError
                C-->>N: Meldung auf stderr, Exit-Code 1
            else angenommen
                MS-->>X: OK
                X-->>S: –
                S-->>C: TaskOverview (due = 2)
                C-->>N: „Erinnerung per E-Mail an … gesendet (2 fällig).“
            end
        end
    end
```

**Bezug:** REQ-27, REQ-28, UC-10 (Alternativen 3b, 3b1), NFR-05, [ADR-008](../architecture/adr/ADR-008-e-mail-mit-smtplib.md). Der `TaskService` kennt den Versand nur über `IMailer`; er erhält ihn erst beim Aufruf von `send_reminder`. Die Einstellungen werden erst gelesen, wenn `--mail` angegeben ist, damit fehlende Mail-Einstellungen keinen anderen Befehl stören. Im Test ersetzt `FakeMailer` den `SmtpMailer`; es entsteht keine Verbindung.
