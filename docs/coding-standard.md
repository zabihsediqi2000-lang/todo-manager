# Coding-Standard

Dieser Standard gilt für allen Python-Code in `src/` und `tests/`. Er wird, wo möglich, automatisch mit **ruff** geprüft ([ADR-005](architecture/adr/ADR-005-entwicklungswerkzeuge.md)). Die Regeln stehen in `pyproject.toml` unter `[tool.ruff]`. Nachweis für NFR-07: `ruff check .` meldet 0 Befunde.

## 1 Grundlage

| Regel | Inhalt | Prüfung |
|---|---|---|
| CS-01 | Stil nach **PEP 8**, Zeilenlänge höchstens 100 Zeichen | ruff `E`, `W` |
| CS-02 | Einheitliche Formatierung (Einrückung, Anführungszeichen, Leerzeilen) | `ruff format` |
| CS-03 | Keine unbenutzten Importe oder Variablen, keine undefinierten Namen | ruff `F` |
| CS-04 | Importe sortiert: Standardbibliothek, Drittanbieter, Projekt | ruff `I` |
| CS-05 | Moderne Syntax für Python 3.12 (z. B. `list[int]`, `X \| None`) | ruff `UP` |
| CS-06 | Häufige Fehlerquellen vermeiden (z. B. veränderliche Standardwerte) | ruff `B`, `SIM` |

## 2 Namen

| Regel | Inhalt | Beispiel |
|---|---|---|
| CS-07 | Bezeichner im Code sind **englisch**, Texte für den Nutzer **deutsch** ([Detailentwurf](design/01-klassendiagramm.md)) | `create_task`, Meldung „Aufgabe 3 angelegt.“ |
| CS-08 | Klassen `PascalCase`, Funktionen und Variablen `snake_case`, Konstanten `UPPER_CASE` (ruff `N`) | `TaskService`, `issue_id`, `MAX_TITLE_LENGTH` |
| CS-09 | Schnittstellen (`typing.Protocol`) beginnen mit `I` | `ITaskRepository`, `IClock`, `IMailer` |
| CS-10 | Private Attribute und Methoden beginnen mit `_` (UML: `-`) | `_tasks`, `_cmd_new` |

## 3 Dokumentation

| Regel | Inhalt | Prüfung |
|---|---|---|
| CS-11 | Jedes Modul, jede Klasse und jede öffentliche Funktion/Methode hat einen **Docstring** (deutsch, Google-Stil mit `Args:`, `Returns:`, `Raises:`) | ruff `D` (in `tests/` ausgenommen) |
| CS-12 | Kommentare erklären das **Warum**, nicht das Was. Verweise auf Anforderungen und Entscheidungen mit ID (z. B. `# REQ-03`, `# ADR-002`), damit die Traceability bis in den Code reicht. **Bewusste Ergänzung (13.12.2026, #95):** Damit der Code auch ohne Python-Vorwissen nachvollziehbar ist, beginnt jede Datei mit Aufgabe, Aufbau und Entstehung, und kurze **Ablaufkommentare** beschreiben die Schritte einer Funktion („Schritt 1: …“). Sie nennen, wo möglich, zugleich das Warum. Nachteil: Kommentare müssen bei jeder Codeänderung mitgepflegt werden; das gehört deshalb zur Code-Review | Code-Review |
| CS-13 | Alle öffentlichen Funktionen haben **Typannotationen** | Code-Review |

## 4 Entwurf und Tests

| Regel | Inhalt |
|---|---|
| CS-14 | Abhängigkeitsrichtung nach [Detailentwurf 1.4](design/01-klassendiagramm.md#14-zuordnung-klassen--komponenten--dateien): `service.py` importiert weder `repository.py` noch `clock.py` noch `mail.py` |
| CS-15 | Fachliche Fehler werden als Unterklasse von `TodoError` geworfen, nicht mit `print` gemeldet |
| CS-16 | Testdateien heißen `test_<modul>.py`, Testfunktionen `test_<verhalten>`; ein Test prüft ein Verhalten. Tests zu einem Akzeptanzkriterium nennen dessen ID im Namen oder Kommentar (z. B. `AK-01.6`) |

## 5 Befehle

```text
ruff check .          # Linter (NFR-07)
ruff format .         # Formatierung
pytest --cov=todo_manager --cov-report=term-missing   # Tests und Abdeckung (NFR-06)
```
