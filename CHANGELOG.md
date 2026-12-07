# Changelog

Alle wesentlichen Änderungen an diesem Projekt werden in dieser Datei dokumentiert.
Format angelehnt an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionierung nach [Semantic Versioning](https://semver.org/lang/de/).

## [Unreleased]

## [0.2.0] – 2026-12-07

Meilenstein: **Architektur und Detailentwurf**

### Hinzugefügt
- Architekturdokumentation in `docs/architecture/` (#5): Architekturtreiber nach ISO/IEC 25010, Qualitätsszenarien QS-1 bis QS-4 und Herleitung mit Attribute-Driven Design, bewertete Architekturstile mit Trade-off, UML-Komponentendiagramm mit bereitgestellten/benötigten Schnittstellen und Ports, Schnittstellenbeschreibung und Fehlerkonzept, Verteilungsdiagramm, 4+1-Sichten, ADR-001 bis ADR-005, Zuordnung aller NFRs zu Entscheidungen
- Detailentwurf in `docs/design/` (#7): UML-Klassendiagramm mit Ausnahmen und Klassenbeschreibungen, Befehle der Kommandozeile, Sequenzdiagramme zu UC-01, UC-03, UC-05 und zum atomaren Speichern, Datenmodell (ER-Sicht, Schema, Lese-/Schreibregeln), Entwurfsprinzipien, SOLID, KISS-Abwägungen, Entwurfsmuster und Selbstbewertung
- Detailanzeige einer Aufgabe (#7): US-12 mit AK-12.1 bis AK-12.3, UC-09, REQ-21 (Could), Befehl `zeigen` im Entwurf. Schließt die beim Entwurf entdeckte Lücke, dass die Beschreibung (REQ-06) nirgends angezeigt wurde.

### Geändert
- Architektur an den Detailentwurf angeglichen (#7): `ITaskRepository.save(collection)`, `ITaskService` ohne eigenes `Protocol` (KISS), Befehlsnamen in ADR-003
- Glossar „Erlaubter Wert“ präzisiert (#7): gespeichert wird die Schreibweise aus dem Glossar (vorher „kleingeschrieben“, was „in Bearbeitung“ widersprach)
- Anforderungen nach Review präzisiert (#3): Leerzeichen im Titel (REQ-02), Höchstlänge der Beschreibung (REQ-06), eindeutige Löschbestätigung (REQ-09), Kombination von Filtern und Sortieren (REQ-17), Feld „Häufigkeit“ in UC-02/UC-03, Groß-/Kleinschreibung bei Priorität und Status (REQ-10, REQ-13, Glossar), neue Akzeptanzkriterien AK-01.4, AK-01.5, AK-09.3

## [0.1.0] – 2026-12-07

Meilenstein: **Anforderungen**

### Hinzugefügt
- Repository-Struktur nach Vorgabe der Projektaufgabe
- Anforderungsdokument in `docs/requirements/`: Produktvision und Zielbaum, Stakeholder und Kontextfacetten, 4 Epics und 11 User Stories mit Akzeptanzkriterien, Use-Case-Diagramm mit Vorlagen und Aktivitätsdiagramm, 20 detaillierte Anforderungen (REQ-01 bis REQ-20), 8 Qualitätsanforderungen, Randbedingungen, Glossar und MoSCoW-Priorisierung
