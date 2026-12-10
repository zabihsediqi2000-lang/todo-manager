# Architektur

Dieser Ordner beschreibt die Softwarearchitektur des To-do-Managers (Meilenstein v0.2). Grundlage sind die Anforderungen in [`docs/requirements/`](../requirements/) und Kursbuch Kap. 3.

## Inhalt

| Datei | Inhalt |
|---|---|
| [01-architekturtreiber-und-add.md](01-architekturtreiber-und-add.md) | Architekturtreiber (ISO/IEC 25010), Qualitätsszenarien QS-1 bis QS-4, Herleitung mit Attribute-Driven Design |
| [02-architekturstil.md](02-architekturstil.md) | Bewertete Alternativen, gewählter Stil, Schichtregeln, Trade-off |
| [03-komponenten-und-schnittstellen.md](03-komponenten-und-schnittstellen.md) | UML-Komponentendiagramm, Verantwortlichkeiten, Schnittstellen, Fehlerbehandlung, Code-Struktur, Verteilungsdiagramm, 4+1-Sichten, Prozesssicht |
| [04-nfr-zuordnung.md](04-nfr-zuordnung.md) | Jede NFR → Taktik → Entscheidung → Nachweis |
| [adr/](adr/) | Architecture Decision Records |
| [diagramme/](diagramme/) | Komponenten- und Verteilungsdiagramm (SVG) |

## Architecture Decision Records

| ADR | Titel | Entscheidungsebene | Status |
|---|---|---|---|
| [ADR-001](adr/ADR-001-schichtenarchitektur.md) | Schichtenarchitektur mit drei Schichten | Architekturstil | Akzeptiert |
| [ADR-002](adr/ADR-002-json-datei-mit-atomarem-schreiben.md) | Lokale JSON-Datei mit atomarem Schreiben | Technologie-Stack, Verteilungsstrategie | Akzeptiert |
| [ADR-003](adr/ADR-003-argparse-fuer-die-kommandozeile.md) | `argparse` für die Kommandozeile | Technologie-Stack, Herkunft von Komponenten | Akzeptiert |
| [ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md) | Schnittstellen und Dependency Injection | Integrationsansatz | Akzeptiert |
| [ADR-005](adr/ADR-005-entwicklungswerkzeuge.md) | pytest, pytest-cov und ruff | Technologie-Stack, Herkunft von Komponenten | Akzeptiert |
| [ADR-006](adr/ADR-006-weboberflaeche-mit-http-server.md) | Weboberfläche mit `http.server` (CR-02) | Technologie-Stack, Verteilung, Herkunft von Komponenten | Akzeptiert; Punkt „kein JavaScript“ geändert durch ADR-007 |
| [ADR-007](adr/ADR-007-javascript-fuer-systembenachrichtigungen.md) | Systembenachrichtigungen über den Browser mit eigener JavaScript-Datei (CR-03) | Technologie-Stack, Herkunft von Komponenten | Akzeptiert |
| [ADR-008](adr/ADR-008-e-mail-mit-smtplib.md) | E-Mail-Erinnerung mit `smtplib`, Zugangsdaten aus Umgebungsvariablen (CR-04) | Technologie-Stack, Sicherheitsmaßnahmen | Akzeptiert |

Jeder ADR enthält **Kontext, Entscheidung mit Begründung und Alternativen, Status und Konsequenzen** (positiv und negativ). Wird eine Entscheidung später geändert, bekommt der alte ADR den Status „Ersetzt durch ADR-xxx“ und wird nicht gelöscht.

**Sicherheitsmaßnahmen** (sechste Entscheidungsebene laut Kursbuch) erhalten keinen eigenen ADR: Bei einem lokalen Einzelnutzer-Programm ohne Netzwerk bestand die Maßnahme aus lokaler Datenhaltung und den Dateirechten des Betriebssystems. Das ist in ADR-002 (inkl. der negativen Konsequenz „unverschlüsselt“) dokumentiert. Für den Webserver (CR-02) kamen Host- und Origin-Prüfung und Sicherheits-Header hinzu (ADR-006). Seit CR-04 gibt es mit dem Mailversand eine Verbindung nach außen; die Sicherheitsmaßnahmen dafür (nur verschlüsselt, Zugangsdaten nur in Umgebungsvariablen, nie in Ausgaben) stehen in ADR-008.

## Kurzfassung

- **Stil:** Schichtenarchitektur (Präsentation → Geschäftslogik → Datenzugriff) in einem Prozess.
- **Kern:** `TaskService` enthält alle Regeln und hängt nur von den Schnittstellen `ITaskRepository`, `IClock` und `IMailer` (CR-04) ab.
- **Speicher:** lokale JSON-Datei, atomar geschrieben.
- **Warum:** Testbarkeit (NFR-06), Wiederherstellbarkeit (NFR-02), Vertraulichkeit (NFR-05).
