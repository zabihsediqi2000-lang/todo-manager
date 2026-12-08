# ADR-005: pytest, pytest-cov und ruff als Entwicklungswerkzeuge

| Feld | Inhalt |
|---|---|
| **Status** | Akzeptiert (07.12.2026) |
| **Entscheidungsebene** | Technologie-Stack (Entwicklung und Qualitätssicherung) und Herkunft von Komponenten |
| **Betrifft** | NFR-06, NFR-07, QS-1 |

## Kontext

Zwei Qualitätsanforderungen müssen **messbar** nachgewiesen werden:

- **NFR-06:** mindestens 80 % Zeilenabdeckung der Kernlogik durch Unit-Tests.
- **NFR-07:** Die statische Analyse meldet 0 Fehler.

Dafür werden ein Testframework, ein Werkzeug zur Abdeckungsmessung und ein Linter benötigt. Sie sind **nur für die Entwicklung** nötig, nicht für den Betrieb.

## Entscheidung

| Zweck | Werkzeug |
|---|---|
| Tests | **pytest** |
| Abdeckung | **pytest-cov** (nutzt coverage.py) |
| Statische Analyse und Formatierung | **ruff** |

Die Werkzeuge werden als **Entwicklungsabhängigkeiten** in `pyproject.toml` eingetragen, getrennt von den (leeren) Laufzeitabhängigkeiten. Die Befehle für die Nachweise lauten:

```text
pytest --cov=todo_manager --cov-report=term-missing
ruff check .
```

**Messbereich für NFR-06:** NFR-06 verlangt 80 % Abdeckung der **Kernlogik ohne Kommandozeilen-Oberfläche**. Deshalb werden `cli.py` und `__main__.py` in `pyproject.toml` von der Abdeckungsmessung ausgeschlossen (`[tool.coverage.run] omit`). Gemessen werden also `model.py`, `service.py`, `repository.py` und `clock.py`. Die CLI wird trotzdem getestet (Integrations- und Akzeptanztests), zählt aber nicht in diese Kennzahl. So kann eine gut getestete Oberfläche keine schwach getestete Kernlogik „schönrechnen“.

**Begründung:** pytest ist der Standard für Python-Tests. Tests sind einfache Funktionen mit `assert`, und Fixtures (z. B. `tmp_path` für temporäre Dateien) passen gut zu den Attrappen aus [ADR-004](ADR-004-schnittstellen-und-dependency-injection.md). pytest-cov liefert die Abdeckungszahl für NFR-06 direkt im Testlauf. ruff vereint Linter und Formatierer in einem schnellen Werkzeug mit einer Konfiguration.

**Betrachtete Alternativen**

| Alternative | Warum verworfen |
|---|---|
| **unittest** (Standardbibliothek) | keine zusätzliche Installation, aber mehr Boilerplate (Testklassen, `self.assertEqual`); weniger komfortable Fixtures |
| **flake8 + black + isort** | drei Werkzeuge mit drei Konfigurationen statt einem |
| **pylint** | sehr gründlich, aber langsam und mit vielen Stilmeldungen, die für ein kleines Projekt mehr Aufwand als Nutzen bringen |

## Konsequenzen

**Positiv**

- + NFR-06 und NFR-07 werden mit je einem Befehl gemessen; das Ergebnis kommt in den Testbericht.
- + Wenig Boilerplate in den Tests; Tests sind leicht zu lesen.
- + Laufzeit bleibt frei von Drittanbieter-Paketen (siehe [ADR-003](ADR-003-argparse-fuer-die-kommandozeile.md)).

**Negativ**

- − Zur Entwicklung müssen drei Pakete installiert werden (Abhängigkeit von PyPI).
- − Zeilenabdeckung sagt nichts darüber, ob die Tests **sinnvoll** prüfen. 80 % Abdeckung ist ein Mindestmaß, kein Qualitätsbeweis; die Testfälle werden deshalb aus den Akzeptanzkriterien abgeleitet.
- − ruff entwickelt sich schnell; Regeln können sich zwischen Versionen ändern. Deshalb wird eine Mindestversion festgelegt.
