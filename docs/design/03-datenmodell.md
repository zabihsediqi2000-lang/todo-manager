# 3 Datenmodell

Die Aufgaben werden in **einer** JSON-Datei gespeichert ([ADR-002](../architecture/adr/ADR-002-json-datei-mit-atomarem-schreiben.md)): standardmäßig `~/.todo-manager/tasks.json`, änderbar über die Umgebungsvariable `TODO_MANAGER_FILE`.

## 3.1 ER-Sicht

```mermaid
erDiagram
    DATENDATEI ||--o{ AUFGABE : enthaelt
    DATENDATEI {
        int version "Formatversion, aktuell 1"
        int next_id "naechste freie ID, groesser als jede vergebene ID"
    }
    AUFGABE {
        int id PK "eindeutig, ab 1, nie wiederverwendet"
        string title "1 bis 100 Zeichen, ohne fuehrende/abschliessende Leerzeichen"
        string description "0 bis 500 Zeichen"
        string priority "hoch | mittel | niedrig"
        string due "JJJJ-MM-TT oder null"
        string status "offen | in Bearbeitung | erledigt"
    }
```

Eine Datendatei enthält beliebig viele Aufgaben (0..*), jede Aufgabe gehört zu genau einer Datendatei. Das entspricht der Komposition `TaskCollection ◆— Task` im [Klassendiagramm](01-klassendiagramm.md). Es gibt nur eine Entität mit Beziehungen; eine relationale Zerlegung (eigene Tabellen für Priorität oder Status) ist nicht nötig, weil beide feste Aufzählungen sind.

## 3.2 Schema

| Feld | JSON-Typ | Pflicht | Regel | Klasse / Attribut | Anforderung |
|---|---|---|---|---|---|
| `version` | Zahl (ganz) | ja | genau `1` | – | Erweiterbarkeit |
| `next_id` | Zahl (ganz) | ja | ≥ 1 und größer als jede `id` | `TaskCollection._next_id` | REQ-03 |
| `tasks` | Liste | ja | darf leer sein | `TaskCollection._tasks` | REQ-20 |
| `tasks[].id` | Zahl (ganz) | ja | ≥ 1, eindeutig | `Task.id` | REQ-03 |
| `tasks[].title` | Text | ja | 1–100 Zeichen, getrimmt | `Task.title` | REQ-01, 02 |
| `tasks[].description` | Text | ja | 0–500 Zeichen (leer = keine Beschreibung) | `Task.description` | REQ-06 |
| `tasks[].priority` | Text | ja | `"hoch"`, `"mittel"` oder `"niedrig"` | `Task.priority` (`Priority.value`) | REQ-05, 10 |
| `tasks[].due` | Text oder `null` | ja | ISO 8601 `JJJJ-MM-TT` oder `null` | `Task.due` | REQ-11 |
| `tasks[].status` | Text | ja | `"offen"`, `"in Bearbeitung"` oder `"erledigt"` | `Task.status` (`Status.value`) | REQ-05, 13 |

**Warum ISO 8601 in der Datei, aber TT.MM.JJJJ in der Bedienung?** Die Anzeige- und Eingabeform ist für den Nutzer gemacht (REQ-11). Die Speicherform ist eindeutig, international üblich und von Python direkt lesbar (`date.fromisoformat`). Umgewandelt wird nur an den Rändern: in der CLI für die Anzeige, im Repository für die Datei.

**Warum `next_id` statt „größte ID + 1“ beim Laden?** Würde die ID aus den vorhandenen Aufgaben berechnet, bekäme nach dem Löschen der Aufgabe mit der höchsten ID die nächste neue Aufgabe dieselbe ID wieder. Das verbietet das Glossar („ID wird nie wiederverwendet“).

## 3.3 Beispiel

```json
{
  "version": 1,
  "next_id": 4,
  "tasks": [
    {
      "id": 1,
      "title": "Steuer abgeben",
      "description": "Belege liegen im Ordner",
      "priority": "hoch",
      "due": "2027-07-31",
      "status": "offen"
    },
    {
      "id": 3,
      "title": "Einkaufen",
      "description": "",
      "priority": "mittel",
      "due": null,
      "status": "in Bearbeitung"
    }
  ]
}
```

Aufgabe 2 wurde gelöscht; ihre ID wird nicht wieder vergeben (`next_id` ist 4).

## 3.4 Regeln für Lesen und Schreiben

| Situation | Verhalten | Anforderung |
|---|---|---|
| Datei existiert nicht | leere Sammlung mit `next_id = 1`; die Datei wird erst beim ersten Speichern angelegt | REQ-20 |
| Datei ist kein gültiges JSON, ein Feld fehlt, hat den falschen Typ oder verletzt eine Regel aus 3.2 | `StorageError` mit Dateipfad; die Datei wird **nicht** überschrieben, damit der Nutzer sie retten kann. Die Regeln für Titel und Beschreibung prüft dabei nicht das Repository selbst: Es erzeugt jede Aufgabe über den Konstruktor von `Task`, der dieselben Invarianten prüft wie bei einer Eingabe (DRY). Das Repository wandelt den `ValidationError` in einen `StorageError` um. | NFR-02, NFR-04 |
| unbekannte `version` | `StorageError` („Datenformat Version X wird nicht unterstützt“) | Erweiterbarkeit |
| Schreiben | UTF-8, eingerückt (2 Leerzeichen), Umlaute im Klartext (`ensure_ascii=False`), Aufgaben nach ID sortiert; atomar laut [sd Speichern](02-sequenzdiagramme.md#24-sd-speichern-atomares-schreiben) | NFR-02, NFR-08 |
