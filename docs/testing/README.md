# Tests

Qualitätssicherung des To-do-Managers (Meilenstein v0.9). Grundlage sind Kursbuch Kap. 6 und die Projektaufgabe Abschnitt 3.5.

| Datei | Inhalt |
|---|---|
| [01-testkonzept.md](01-testkonzept.md) | Ziele, Teststufen, Ableitung der Testfälle, Werkzeuge, Endekriterien |
| [02-akzeptanztests.md](02-akzeptanztests.md) | jedes Akzeptanzkriterium als Testfall mit zugehörigen Tests (CLI und Web), manuelle Browsertests, Protokoll für den Benutzbarkeitstest (NFR-03) |
| [03-testbericht.md](03-testbericht.md) | Ergebnisse, Abdeckung, gefundene Fehler mit Issues, Nachweis NFR-01 bis NFR-08 |

Die Tests selbst liegen in [`tests/`](../../tests/): `tests/unit/` und `tests/integration/`. Ausführen mit `pytest` bzw. `pytest --cov` (siehe [README](../../README.md#tests-und-code-prüfung)).
