# 4 Zuordnung der Qualitätsanforderungen zur Architektur

Diese Tabelle zeigt für **jede** nichtfunktionale Anforderung, durch welche Architekturentscheidung sie erfüllt wird und wie das nachgewiesen wird. Die Ergebnisse der Nachweise stehen im [Testbericht 3.5](../testing/03-testbericht.md#35-nachweis-der-qualitätsanforderungen). Damit ist jede NFR aus [`06-nichtfunktionale-anforderungen.md`](../requirements/06-nichtfunktionale-anforderungen.md) mindestens einer Entscheidung zugeordnet.

| NFR | Kurzform | Szenario | Taktik / Architekturmittel | Entscheidung | Nachweis |
|---|---|---|---|---|---|
| **NFR-01** | 1.000 Aufgaben in ≤ 1 s | – (kein Treiber) | kleine lokale Datei, einmal laden, im Speicher filtern und sortieren | [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md) | Lasttest mit 1.000 generierten Aufgaben und Zeitmessung |
| **NFR-02** | kein Datenverlust bei Abbruch | QS-2 | atomares Schreiben (temporäre Datei + `os.replace`) | [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md) | Test, der einen Fehler während des Schreibens erzwingt; danach ist die alte Datei unverändert lesbar |
| **NFR-03** | Erstnutzer in ≤ 2 min | – | Weboberfläche: beschriftetes Formular, Auswahllisten für Priorität und Status, Frist als Textfeld mit Formatangabe TT.MM.JJJJ (nach dem Benutzbarkeitstest, #62), Rückmeldung nach jeder Aktion; Kommandozeile: automatische Hilfe aus `argparse`, Unterbefehle je Use Case | [ADR-006](adr/ADR-006-weboberflaeche-mit-http-server.md), [ADR-003](adr/ADR-003-argparse-fuer-die-kommandozeile.md) | Benutzbarkeitstest mit 3 Personen: Durchgang 2 am 13.12.2026 erfüllt (#86) |
| **NFR-04** | verständliche Fehlermeldungen | – | Validierung an genau einer Stelle (Geschäftslogik), Übersetzung in Text an genau einer Stelle je Oberfläche (CLI bzw. Web); Fehlerkonzept in [3.2](03-komponenten-und-schnittstellen.md#fehlerbehandlung-über-schichtgrenzen) | [ADR-001](adr/ADR-001-schichtenarchitektur.md), [ADR-003](adr/ADR-003-argparse-fuer-die-kommandozeile.md), [ADR-006](adr/ADR-006-weboberflaeche-mit-http-server.md) | Review aller Fehlermeldungen; Akzeptanztests zu REQ-02, 06, 10, 12, 13 |
| **NFR-05** | keine Daten an andere Rechner, außer der ausdrücklich aufgerufenen E-Mail-Erinnerung *(geändert durch CR-02 und CR-04)* | QS-4 | lokale Datenhaltung, ein Knoten; Webserver nur an `127.0.0.1`; Prüfung von `Host` und `Origin` gegen fremde Webseiten; Sicherheits-Header; Verbindung nach außen nur in `mail.py`, nur verschlüsselt und nur mit fälligen Aufgaben | [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md), [ADR-001](adr/ADR-001-schichtenarchitektur.md) (Microservices/Cloud verworfen), [ADR-006](adr/ADR-006-weboberflaeche-mit-http-server.md) | Code-Review: `http.server` nur in `web.py`, `smtplib` nur in `mail.py`, kein `urllib`, `requests` u. Ä.; Integrationstests in `tests/integration/test_web_server.py` |
| **NFR-06** | ≥ 80 % Abdeckung der Kernlogik | QS-1 | Schichten (Logik ohne Oberfläche), Dependency Injection mit Attrappen für Speicher und Uhr | [ADR-001](adr/ADR-001-schichtenarchitektur.md), [ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md), [ADR-005](adr/ADR-005-entwicklungswerkzeuge.md) | `pytest --cov` |
| **NFR-07** | Linter ohne Fehler | – | einheitliches Werkzeug mit fester Konfiguration | [ADR-005](adr/ADR-005-entwicklungswerkzeuge.md) | `ruff check .` meldet 0 Fehler |
| **NFR-08** | Windows 11 und Ubuntu 24.04 | – | nur Standardbibliothek zur Laufzeit; plattformneutrale Pfade (`pathlib`) und `os.replace` | [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md), [ADR-003](adr/ADR-003-argparse-fuer-die-kommandozeile.md) | Testlauf auf beiden Systemen (lokal bzw. GitHub Actions) |

## Zusätzliches Szenario ohne eigene NFR

| Szenario | Taktik | Entscheidung |
|---|---|---|
| **QS-3** Speicherformat austauschbar (JSON → SQLite) | Datenzugriff hinter `ITaskRepository` kapseln; Verdrahtung nur in den Composition Roots `__main__.py` und `web_main.py` | [ADR-001](adr/ADR-001-schichtenarchitektur.md), [ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md) |

QS-3 leitet sich nicht aus einer einzelnen NFR ab, sondern aus der Projektaufgabe (Wartbarkeit, Änderbarkeit) und dem verworfenen „Won't“-Wunsch nach Synchronisation, der später eine andere Speicherung erfordern könnte.

## Randbedingungen

| Randbedingung | Berücksichtigt durch |
|---|---|
| RB-01 Python 3.12 | alle ADRs; Verteilungsdiagramm |
| RB-02 Termin 18.12.2026 / RB-03 eine Person | Verwerfen aufwendiger Stile (ADR-001) und von SQLite (ADR-002) |
| RB-05 Bedienung im Browser und über die Kommandozeile *(geändert durch CR-02)* | ADR-006 (Browser), ADR-003 (Kommandozeile) |
| RB-06 keine kostenpflichtigen Dienste | ADR-002 (keine Cloud), ADR-005 (freie Werkzeuge) |
