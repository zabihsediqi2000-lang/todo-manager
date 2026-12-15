# To-do-Manager

[![CI](https://github.com/zabihsediqi2000-lang/todo-manager/actions/workflows/ci.yml/badge.svg)](https://github.com/zabihsediqi2000-lang/todo-manager/actions/workflows/ci.yml)

Einzelprojekt im Modul **Software Engineering (WS 2026/27)**, Hochschule Flensburg, Prof. Dr. Kai Petersen.

Ein kleiner To-do-Manager zum Organisieren von Aufgaben mit Prioritäten, Fristen und Status.

> Status: in Entwicklung (Version 0.3). Bedienung im Browser oder über die Kommandozeile.

## Repository-Struktur

| Ordner / Datei | Inhalt |
|---|---|
| `docs/requirements/` | Produktvision, Stakeholder, Use Cases, User Stories, nichtfunktionale Anforderungen |
| `docs/architecture/` | Architekturstil, Komponentendiagramm, Architecture Decision Records (ADRs) |
| `docs/design/` | Klassen- und Sequenzdiagramme, Datenmodell, Entwurfsprinzipien |
| `docs/testing/` | Testkonzept, Akzeptanztests, Testbericht |
| `docs/change-request.md` | Änderungen an den Anforderungen mit Impact-Analyse |
| `docs/traceability.md` | Traceability-Matrix: Anforderung → Entwurf → Code → Test |
| `docs/reflexion.md` | Reflexion zum Projekt |
| `docs/ki-nutzung.md` | Offenlegung der KI-Nutzung: Harness, jede Nutzung, was selbst geprüft wurde |
| `CLAUDE.md` | Arbeitsregeln für die KI (Claude Code), Teil der KI-Offenlegung |
| `docs/coding-standard.md` | Coding-Standard (geprüft mit ruff) |
| `pyproject.toml` | Projekt- und Werkzeugkonfiguration |
| `src/todo_manager/` | Quellcode (Python). Einstieg zum Lesen: `__init__.py` erklärt, welche Datei wofür zuständig ist |
| `tests/` | Automatisierte Tests |
| `CHANGELOG.md` | Änderungen je Release |

**Den Code nachvollziehen:** Jede Datei beginnt mit einem Kopfkommentar: Aufgabe in der Architektur, Begründung der wichtigsten Entscheidungen, Aufbau der Datei und wann sie in welchem Issue entstanden ist. Kommentare im Code nennen die Anforderung, das Akzeptanzkriterium, die Entscheidung (ADR) oder das Issue, aus dem eine Stelle stammt (Coding-Standard CS-12). Die ganze Entstehung Schritt für Schritt zeigen die [Issues](https://github.com/zabihsediqi2000-lang/todo-manager/issues?q=is%3Aissue), [Pull Requests](https://github.com/zabihsediqi2000-lang/todo-manager/pulls?q=is%3Apr) und das CHANGELOG.

## Installation

Voraussetzung: **Python 3.12 oder neuer**. Für den Betrieb werden keine Drittanbieter-Pakete benötigt (ADR-003, ADR-005). Node.js bzw. `npm` wird nicht verwendet.

Alle Befehle im Projektordner `todo-manager` ausführen (Windows, PowerShell):

```powershell
# 1. Virtuelle Umgebung anlegen (nur beim ersten Mal)
py -3.12 -m venv .venv

# 2. Virtuelle Umgebung aktivieren
.\.venv\Scripts\Activate.ps1

# 3. Projekt mit Entwicklungswerkzeugen (pytest, pytest-cov, ruff) installieren
pip install -e ".[dev]"
```

Unter macOS/Linux lautet Schritt 1 `python3 -m venv .venv` und Schritt 2 `source .venv/bin/activate`.

Falls PowerShell das Aktivierungsskript blockiert, einmalig ausführen:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Tests und Code-Prüfung

Bei aktivierter virtueller Umgebung:

```powershell
# Alle automatisierten Tests ausführen
pytest

# Tests mit Messung der Testabdeckung (Kernlogik, NFR-06)
pytest --cov

# Zur Information: Abdeckung des ganzen Codes mit Zweigen (Testbericht 3.3)
pytest --cov --cov-config=tests/coverage-gesamt.ini

# Coding-Standard prüfen (docs/coding-standard.md, NFR-07)
ruff check .
ruff format --check src tests
```

Dieselben Prüfungen laufen bei jedem Push und Pull Request automatisch auf GitHub unter Windows und Ubuntu 24.04 ([`.github/workflows/ci.yml`](.github/workflows/ci.yml), NFR-08). Der Lauf schlägt fehl, wenn die Abdeckung der Kernlogik unter 80 % fällt (NFR-06).

## Start im Browser

Bei aktivierter virtueller Umgebung:

```powershell
todo-web
```

Der Browser öffnet sich mit `http://127.0.0.1:8000/`. Dort lassen sich Aufgaben anlegen, filtern, sortieren, im Detail ansehen, bearbeiten, im Status ändern und löschen. Das Terminal muss geöffnet bleiben, solange die Seite benutzt wird. **Beenden** mit `Strg+C` im Terminal.

| Option | Wirkung |
|---|---|
| `--port 8001` | anderer Port, falls 8000 belegt ist |
| `--kein-browser` | Browser nicht automatisch öffnen |

**„Port 8000 ist belegt“** heißt meist: `todo-web` läuft schon in einem anderen Terminal. Dann keinen zweiten Server starten, sondern einfach `http://127.0.0.1:8000/` im Browser öffnen.

Die Seite ist nur auf dem eigenen Rechner erreichbar (`127.0.0.1`). Browser und Kommandozeile verwenden dieselbe Datendatei.

**Farben und Erinnerung** (CR-03): Überfällige und heute fällige Aufgaben sind **rot**, Aufgaben der nächsten 3 Tage **gelb**, erledigte Aufgaben haben einen **grünen Haken**. Über der Liste stehen das Datum, ein Erinnerungshinweis und Kennzahlen mit Fortschrittsbalken. Mit „Erinnerungen am Computer aktivieren“ meldet sich zusätzlich Windows mit einer Benachrichtigung, sobald eine Aufgabe fällig ist, und zwar höchstens einmal pro Tag und Aufgabe. Das klappt nur, **solange `todo-web` läuft und die Seite in einem Browser-Tab geöffnet ist** ([ADR-007](docs/architecture/adr/ADR-007-javascript-fuer-systembenachrichtigungen.md)). `todo liste` zeigt fällige Aufgaben in einer Zeile über der Tabelle.

## Bedienung über die Kommandozeile

Alternativ startet das Programm mit `todo` (oder `python -m todo_manager`). Jeder Aufruf führt einen Befehl aus:

| Befehl | Wirkung | Beispiel |
|---|---|---|
| `neu TITEL [-b TEXT] [-p PRIORITÄT] [-f TT.MM.JJJJ]` | Aufgabe anlegen (Standard: Priorität „mittel“, Status „offen“) | `todo neu "Steuer abgeben" -p hoch -f 31.07.2027` |
| `bearbeiten ID [-t TITEL] [-b TEXT] [-p PRIORITÄT] [-f TT.MM.JJJJ \| --keine-frist]` | nur die angegebenen Felder ändern | `todo bearbeiten 1 -f 01.08.2027` |
| `status ID STATUS` | Status setzen: offen, in Bearbeitung, erledigt | `todo status 1 erledigt` |
| `liste [--status STATUS] [--prioritaet PRIORITÄT] [--sortieren {frist,prioritaet}]` | Aufgaben als Tabelle, gefiltert und sortiert | `todo liste --status offen --sortieren frist` |
| `zeigen ID` | eine Aufgabe mit allen Feldern | `todo zeigen 1` |
| `loeschen ID` | Aufgabe löschen, nur nach Bestätigung mit „j“ | `todo loeschen 1` |

Priorität und Status dürfen groß oder klein geschrieben werden. Texte mit Leerzeichen gehören in Anführungszeichen. Die Hilfe zeigt `todo --help` bzw. `todo BEFEHL --help`.

Beispiel:

```text
> todo neu "Steuer abgeben" -p hoch -f 31.07.2027
Aufgabe 1 angelegt.
> todo neu Einkaufen -f 05.12.2026
Aufgabe 2 angelegt.
> todo liste
Erinnerung: 1 Aufgabe ist fällig (1 überfällig, 0 heute fällig).
ID | Titel          | Priorität | Frist                 | Status
---+----------------+-----------+-----------------------+-------
 1 | Steuer abgeben | hoch      | 31.07.2027            | offen
 2 | Einkaufen      | mittel    | 05.12.2026 ÜBERFÄLLIG | offen
```

**Datendatei:** Die Aufgaben stehen in `~/.todo-manager/tasks.json` (unter Windows `C:\Users\NAME\.todo-manager\tasks.json`). Mit der Umgebungsvariable `TODO_MANAGER_FILE` lässt sich eine andere Datei wählen, z. B. zum Ausprobieren:

```powershell
$env:TODO_MANAGER_FILE = "$env:TEMP\todo-test.json"
```

**Exit-Codes:** 0 = Erfolg, 1 = fachlicher Fehler (z. B. unbekannte ID, ungültige Frist), 2 = falsche Befehlssyntax.
