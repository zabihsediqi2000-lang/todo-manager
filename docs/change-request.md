# Änderungen an den Anforderungen und Impact-Analyse

## Hinweis zur Änderungsanforderung des Lehrenden

Laut Projektaufgabe (Abschnitt 3, Punkt 6) war für den 13.11.2026 eine Änderungsanforderung des Lehrenden vorgesehen. Laut Nachricht von Prof. Dr. Petersen (Stud.IP) wird **keine** Änderungsanforderung gestellt; sie ist nicht Teil der Bewertung.

Um trotzdem zu zeigen, wie eine Änderung nachvollziehbar durch alle Artefakte gezogen wird (Lernziel LZ6), dokumentiert diese Datei eine **im Projekt selbst entstandene Änderung**.

## CR-01: Detailanzeige einer Aufgabe

| Feld | Inhalt |
|---|---|
| **ID** | CR-01 |
| **Datum** | 07.12.2026 |
| **Auslöser** | Beim Detailentwurf (Befehlsübersicht der CLI) fiel auf: Die Beschreibung einer Aufgabe (REQ-06) wird gespeichert, aber in keiner Anforderung angezeigt. Die Tabelle nach REQ-14 hat dafür keine Spalte. Der Nutzer könnte eine Beschreibung eingeben und nie wieder sehen. |
| **Art** | Ergänzung (fehlende Anforderung) |
| **Entscheidung** | Angenommen durch den Entwickler am 07.12.2026 |
| **Issue / PR** | [#7](https://github.com/zabihsediqi2000-lang/todo-manager/issues/7), [PR #8](https://github.com/zabihsediqi2000-lang/todo-manager/pull/8) |
| **Priorität** | Could (wie REQ-06, von dem sie abhängt) |

### Impact-Analyse

Welche Artefakte sind betroffen, und was ändert sich?

| Artefakt | Betroffen? | Änderung | Stand |
|---|---|---|---|
| Ziele ([01](requirements/01-vision-und-ziele.md)) | ja | Z-0 wird direkt durch US-12 unterstützt | erledigt |
| Epics ([03](requirements/03-epics-und-user-stories.md)) | ja | EP-03 um „einzelne Aufgaben im Detail nachlesen“ erweitert | erledigt |
| User Stories ([03](requirements/03-epics-und-user-stories.md)) | ja | neu: **US-12** mit AK-12.1 bis AK-12.3 | erledigt |
| Use Cases ([04](requirements/04-use-cases.md)) | ja | neu: **UC-09** (Diagramm und Vorlage), «include» UC-06 | erledigt |
| Funktionale Anforderungen ([05](requirements/05-funktionale-anforderungen.md)) | ja | neu: **REQ-21**; REQ-08 und REQ-20 zusätzlich UC-09/US-12 zugeordnet | erledigt |
| Qualitätsanforderungen ([06](requirements/06-nichtfunktionale-anforderungen.md)) | nein | Die Detailausgabe fällt unter NFR-04 (Fehlermeldung bei unbekannter ID) | – |
| Priorisierung ([07](requirements/07-priorisierung.md)) | ja | REQ-21 als Could mit Begründung | erledigt |
| Architektur ([03](architecture/03-komponenten-und-schnittstellen.md), [ADR-003](architecture/adr/ADR-003-argparse-fuer-die-kommandozeile.md)) | gering | neue Operation `get_task_info` in `ITaskService`; Befehl `zeigen` in ADR-003. Keine neue Komponente, keine neue Abhängigkeit, kein neuer ADR nötig | erledigt |
| Detailentwurf ([01](design/01-klassendiagramm.md)) | ja | `TaskService.get_task_info`, `CommandLineInterface._cmd_show` und `_format_details`; `TaskListItem` umbenannt in `TaskInfo`, weil es nicht mehr nur in der Liste vorkommt; Befehl `zeigen`, Format der Detailausgabe | erledigt |
| Datenmodell ([03](design/03-datenmodell.md)) | nein | Die Beschreibung ist bereits gespeichert | – |
| Code (`src/`) | ja | `service.py`, `cli.py`, `model.py` | offen (v0.3) |
| Tests (`tests/`, `docs/testing/`) | ja | Unit-Test für `get_task_info`, Akzeptanztests zu AK-12.1 bis AK-12.3 | offen (v0.3 / v0.9) |
| Traceability ([traceability.md](traceability.md)) | ja | Zeile für REQ-21 | offen (v1.0) |
| README (Bedienung) | ja | Befehl `zeigen` | offen (v0.3) |

**Bewertung:** Die Änderung ist klein und lokal. Dank der Schichtenarchitektur betrifft sie nur die Präsentation (neuer Befehl) und eine lesende Operation im Service. Datenzugriff, Datenformat und Architekturentscheidungen bleiben unverändert. Die Spalte „Stand“ wird bei den nächsten Meilensteinen fortgeschrieben.
