# 4 Zuordnung der Qualitätsanforderungen zur Architektur

Diese Tabelle zeigt für **jede** nichtfunktionale Anforderung, durch welche Architekturentscheidung sie erfüllt wird und wie das später nachgewiesen wird. Damit ist jede NFR aus [`06-nichtfunktionale-anforderungen.md`](../requirements/06-nichtfunktionale-anforderungen.md) mindestens einer Entscheidung zugeordnet.

| NFR | Kurzform | Szenario | Taktik / Architekturmittel | Entscheidung | Nachweis (geplant) |
|---|---|---|---|---|---|
| **NFR-01** | 1.000 Aufgaben in ≤ 1 s | – (kein Treiber) | kleine lokale Datei, einmal laden, im Speicher filtern und sortieren | [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md) | Lasttest mit 1.000 generierten Aufgaben und Zeitmessung |
| **NFR-02** | kein Datenverlust bei Abbruch | QS-2 | atomares Schreiben (temporäre Datei + `os.replace`) | [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md) | Test, der einen Fehler während des Schreibens erzwingt; danach ist die alte Datei unverändert lesbar |
| **NFR-03** | Erstnutzer in ≤ 2 min | – | automatische Hilfe aus `argparse`; Unterbefehle je Use Case | [ADR-003](adr/ADR-003-argparse-fuer-die-kommandozeile.md) | Benutzbarkeitstest mit 3 Personen |
| **NFR-04** | verständliche Fehlermeldungen | – | Validierung an genau einer Stelle (Geschäftslogik), Übersetzung in Text an genau einer Stelle (CLI); Fehlerkonzept in [3.2](03-komponenten-und-schnittstellen.md#fehlerbehandlung-über-schichtgrenzen) | [ADR-001](adr/ADR-001-schichtenarchitektur.md), [ADR-003](adr/ADR-003-argparse-fuer-die-kommandozeile.md) | Review aller Fehlermeldungen; Akzeptanztests zu REQ-02, 06, 10, 12, 13 |
| **NFR-05** | kein Netzwerk | QS-4 | lokale Datenhaltung, ein Knoten, keine Netzwerk-Bibliothek | [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md), [ADR-001](adr/ADR-001-schichtenarchitektur.md) (Microservices/Cloud verworfen) | Code-Review: kein Import von `socket`, `urllib`, `http` u. Ä. |
| **NFR-06** | ≥ 80 % Abdeckung der Kernlogik | QS-1 | Schichten (Logik ohne CLI), Dependency Injection mit Attrappen für Speicher und Uhr | [ADR-001](adr/ADR-001-schichtenarchitektur.md), [ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md), [ADR-005](adr/ADR-005-entwicklungswerkzeuge.md) | `pytest --cov` |
| **NFR-07** | Linter ohne Fehler | – | einheitliches Werkzeug mit fester Konfiguration | [ADR-005](adr/ADR-005-entwicklungswerkzeuge.md) | `ruff check .` meldet 0 Fehler |
| **NFR-08** | Windows 11 und Ubuntu 24.04 | – | nur Standardbibliothek zur Laufzeit; plattformneutrale Pfade (`pathlib`) und `os.replace` | [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md), [ADR-003](adr/ADR-003-argparse-fuer-die-kommandozeile.md) | Testlauf auf beiden Systemen (lokal bzw. GitHub Actions) |

## Zusätzliches Szenario ohne eigene NFR

| Szenario | Taktik | Entscheidung |
|---|---|---|
| **QS-3** Speicherformat austauschbar (JSON → SQLite) | Datenzugriff hinter `ITaskRepository` kapseln; Verdrahtung nur in `__main__.py` | [ADR-001](adr/ADR-001-schichtenarchitektur.md), [ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md) |

QS-3 leitet sich nicht aus einer einzelnen NFR ab, sondern aus der Projektaufgabe (Wartbarkeit, Änderbarkeit) und dem verworfenen „Won't“-Wunsch nach Synchronisation, der später eine andere Speicherung erfordern könnte.

## Randbedingungen

| Randbedingung | Berücksichtigt durch |
|---|---|
| RB-01 Python 3.12 | alle ADRs; Verteilungsdiagramm |
| RB-02 Termin 18.12.2026 / RB-03 eine Person | Verwerfen aufwendiger Stile (ADR-001) und von SQLite (ADR-002) |
| RB-05 Kommandozeile | ADR-003 |
| RB-06 keine kostenpflichtigen Dienste | ADR-002 (keine Cloud), ADR-005 (freie Werkzeuge) |
