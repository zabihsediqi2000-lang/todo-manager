# To-do-Manager

Einzelprojekt im Modul **Software Engineering (WS 2026/27)**, Hochschule Flensburg, Prof. Dr. Kai Petersen.

Ein kleiner To-do-Manager zum Organisieren von Aufgaben mit Prioritäten, Fristen und Status.

> Status: in Entwicklung. Installation und Tests sind unten beschrieben; Start und Bedienung werden ergänzt, sobald die Kommandozeilen-Oberfläche existiert.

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
| `docs/ki-nutzung.md` | Offenlegung der KI-Nutzung |
| `docs/coding-standard.md` | Coding-Standard (geprüft mit ruff) |
| `pyproject.toml` | Projekt- und Werkzeugkonfiguration |
| `src/todo_manager/` | Quellcode (Python) |
| `tests/` | Automatisierte Tests |
| `CHANGELOG.md` | Änderungen je Release |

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

# Coding-Standard prüfen (docs/coding-standard.md, NFR-07)
ruff check .
```

## Start und Bedienung

_Folgt mit Release v0.3._ Die Kommandozeilen-Oberfläche (Befehl `todo`) ist noch nicht implementiert.
