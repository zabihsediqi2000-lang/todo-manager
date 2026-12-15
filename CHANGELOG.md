# Changelog

Alle wesentlichen Änderungen an diesem Projekt werden in dieser Datei dokumentiert.
Format angelehnt an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionierung nach [Semantic Versioning](https://semver.org/lang/de/).

## [1.0.0] – 2026-12-15

Meilenstein: **Abgabe**, endgültiger Stand. Der Tag `v1.0` wurde dafür ein letztes Mal verschoben: Er stand zuerst auf `e0ad337` (13.12.2026, erster Abgabestand), dann auf `e186458` (14.12.2026, nach der Abschlussdurchsicht #102 bis #105) und zeigt seit dem 15.12.2026 auf diesen Stand. Nach dem Merge von #124 wurde er am selben Tag noch einmal nachgezogen, weil persönliche Zitate aus der KI-Nutzung neutral gefasst und der Status in der README aktualisiert wurden (#125), und ein letztes Mal für die Zusammenfassung am Anfang der KI-Nutzung (#127). Grund: Nach einer strengen Probe-Begutachtung am 14.12.2026 wurden die Erinnerung per E-Mail entfernt (CR-05), die Browsertests selbst wiederholt, die Abdeckung des ganzen Codes gemessen, der Benutzbarkeitstest der Kommandozeile durchgeführt und die Reflexion ergänzt. Bis auf die entfernte E-Mail-Erinnerung verhält sich das Programm wie am 14.12.2026.

### Hinzugefügt

- KI-Nutzung: Zusammenfassung in ganzen Sätzen am Anfang; die ausführliche Tabelle bleibt (#127).
- KI-Nutzung: Abschnitt 1.6 fasst zusammen, was der Projektverantwortliche selbst gemacht hat (#125).
- Reflexion: eigener Absatz zum Anteil der KI im Abschnitt „Meine Erfahrung mit KI“ (#123).
- Zwei Tests für seltene Fehlerfälle (#114): Das Speichern scheitert schon beim Anlegen der Zwischendatei (`test_abort_while_saving_keeps_old_file_nfr_02[mkstemp]`), und der Browser kündigt ein zu großes Formular an, schickt aber weniger (`test_too_large_form_that_ends_early_is_rejected`). 380 → 382 Tests.
- Messung der Testabdeckung des ganzen Codes mit Zweigen (`tests/coverage-gesamt.ini`, #114): 99 %. Tabelle je Modul und Erklärung der drei übrigen Stellen im Testbericht 3.3; Befehl in README und Testkonzept.
- Benutzbarkeitstest der Kommandozeile (NFR-03, Durchgang 3) am 15.12.2026 mit fünf Personen (#116): alle legten die Aufgabe richtig an, unabhängig war aber nur P1 (0:20, allein mit `todo --help`). P2 und P3 kannten den Befehl vorher, bei P4 und P5 ist das nicht auszuschließen. NFR-03 ist für die Kommandozeile damit nicht belegt; die Mängel im Ablauf und die Lehre daraus stehen in Akzeptanztests 2.3.
- Benutzbarkeitstest der Kommandozeile: sechste Person nachgetragen (#119). Sie gab den Befehl ein, bevor sie die Hilfe aufrief, und wird deshalb nicht als unabhängig gewertet; ein weiterer Versuch ohne geleerten Bildschirm ist als nicht gewertet vermerkt. Damit bleibt es bei 1 von 6 unabhängigen Personen. In der Reflexion steht dazu ein eigener Absatz des Projektverantwortlichen („Was würde ich anders machen?“).

### Behoben

- Reflexion: veraltete Angaben korrigiert (#121), 382 statt 426 Tests; der zweifache Benutzbarkeitstest betrifft den Browser, der Test der Kommandozeile ist ergänzt.

### Entfernt

- CR-05 Erinnerung per E-Mail entfernt (#110): Befehl `todo erinnern` (auch mit `--mail`), `mail.py` (`SmtpMailer`, `MailSettings`), `IMailer`, `send_reminder`, `MailError` und die Attrappe `FakeMailer`; dazu 46 Tests (426 → 380). US-16, REQ-27 und REQ-28 sind gestrichen, ADR-008 ist aufgehoben, NFR-05 gilt wieder ohne Ausnahme. Erhalten bleiben der Erinnerungshinweis in `todo liste` und im Browser (REQ-25) und die Systembenachrichtigung im Browser (REQ-26).

### Geändert

- Dokumente auf den Stand nach CR-05 gebracht (#110): Anforderungen und Use-Case-Diagramm, Architektur mit Komponenten- und Verteilungsdiagramm (ohne Mailserver), Detailentwurf, Coding-Standard, Akzeptanztests (TC-50 bis TC-54 und M-09 entfallen), Testbericht, Traceability, README, `CLAUDE.md` und KI-Nutzung.
- Browsertests M-02 bis M-06 und M-08 am 14.12.2026 auf dem Stand nach CR-05 wiederholt (#112): M-02, M-03 und M-05 hat der Projektverantwortliche selbst durchgeführt, M-04, M-06 und M-08 Claude; alle bestanden. Den Knopf „Erinnerungen aktivieren“ zeigte der Browser der Claude-App in M-08 nicht, weil er Benachrichtigungen blockiert. Akzeptanztests, Testbericht und KI-Nutzung ergänzt; die Zeile zu CR-05 in der KI-Nutzung um das selbst Geprüfte vervollständigt.

## [1.0.0] – 2026-12-14 (vorheriger Stand des Tags `v1.0`)

Meilenstein: **Traceability, Reflexion und Abgabe**. Das Programm verhält sich wie in 0.9.0; hinzugekommen sind Kommentare und der Abschluss der Dokumente. Der Tag `v1.0` stand zuerst auf `e0ad337` (13.12.2026) und wurde nach der Abschlussdurchsicht am 14.12.2026 auf diesen Stand gesetzt (#105).

### Geändert

- Code ausführlicher kommentiert, damit er sich ohne Vorwissen nachvollziehen lässt (#93): Jede Datei (Python, JavaScript, CSS, Tests) beginnt mit Aufgabe, Begründung, Aufbau und Entstehung (Datum und Issue); nicht offensichtliche Stellen erklären das Warum mit Verweis auf REQ, AK, NFR, ADR oder Issue (CS-12). Keine Verhaltensänderung.
- Ablaufkommentare in allen Programmdateien (#95): Imports, Konstanten und jeder Schritt einer Funktion sind in einfachem Deutsch erklärt; CS-12 im Coding-Standard entsprechend ergänzt. Keine Verhaltensänderung.
- Durchsicht der Kommentare (#97): 9 ungenaue oder falsche Verweise und Aussagen korrigiert (z. B. REQ-20 statt REQ-18, AK-13.1 statt M-01); KI-Nutzung um den 13.12. ergänzt.
- KI-Nutzung um die eigene Durchsicht der Kommentare ergänzt (#99).
- Testbericht, Traceability und Akzeptanztests auf den Stand von v1.0 gebracht; Installation nach README in einer frischen Kopie geprüft (#13).
- Abschlussdurchsicht gegen die Aufgabenstellung (#102 bis #105):
  - Akzeptanztests: Jeder Testfall übernimmt aus seinem AK wörtlich Ausgangslage, Eingabe und erwartetes Ergebnis; die Tests dazu stehen je Epic in einer eigenen Tabelle „Nachweis“. AK-13.4 ist jetzt als Gegeben–Wenn–Dann formuliert. Behoben: Eine Leerzeile in der Tabelle EP-02 ließ TC-17 bis TC-19 auf GitHub als Text erscheinen (#103).
  - KI-Offenlegung: neuer Abschnitt „Harness“ (Werkzeug, Rechte, Grenzen, Vorgaben, Ablauf, Kennzeichnung) und `CLAUDE.md` mit den Arbeitsregeln; erste Zeile auf den 04.12.2026 korrigiert, zwei fehlende Zeilen (04.12. und 07.12.2026) ergänzt. Die README nennt `CLAUDE.md` und wieder die Option `--kein-browser` (#102).
  - Use-Case-Diagramm und Aktivitätsdiagramm UC-01 als SVG in der UML-Notation des Kursbuchs statt als Mermaid-Flussdiagramm; Inhalt unverändert (#104).
  - Testbericht, Traceability und KI-Nutzung auf den Stand vom 14.12.2026 gebracht (#105).

## [0.9.0] – 2026-12-13

Meilenstein: **Tests, Akzeptanztests und Testbericht**; außerdem CR-03 und CR-04.

### Hinzugefügt
- CR-04 Erinnerung per E-Mail (#72): Befehl `todo erinnern` und `todo erinnern --mail`; Versand mit `smtplib` nur verschlüsselt, Zugangsdaten aus Umgebungsvariablen `TODO_MAIL_*` (ADR-008); Anleitung für Einrichtung und Windows-Aufgabenplanung in der README; US-16, REQ-27, REQ-28, NFR-05 geändert, Akzeptanztests TC-50 bis TC-54 und M-09
- CR-03 Dringende Aufgaben hervorheben und erinnern (#68): Weboberfläche mit roten (fällig) und gelben (bald fällig) Zeilen, grünem Haken bei erledigten Aufgaben, Frist als Text („morgen“, „seit 5 Tagen“), Datum, Kennzahlen mit Fortschrittsbalken und Erinnerungshinweis; Systembenachrichtigung über den Browser (`static/erinnerung.js`, Abfrage `/erinnerungen`, ADR-007); Erinnerungszeile bei `todo liste`. Anforderungen US-14, US-15, UC-10, REQ-23 bis REQ-26, Glossar, Impact-Analyse, Klassendiagramm, Akzeptanztests TC-39 bis TC-49 und M-07/M-08, Traceability
- Reflexion `docs/reflexion.md` (Stand 09.12.2026): was gut lief, was ich anders machen würde, Erfahrung mit KI, hilfreichste Artefakte; Ergänzung um den Benutzbarkeitstest folgt (#60)

### Geändert
- KI-Nutzung: Spalte „Selbst geprüft / verändert“ für alle Zeilen ausgefüllt, mit Kontrollfragen (#90)
- Reflexion um den Benutzbarkeitstest ergänzt (#88)
- Benutzbarkeitstest Durchgang 2 (13.12.2026) mit drei neuen Personen: alle drei richtig in 0:10, 0:26 und 0:12; NFR-03 für die Weboberfläche erfüllt (#86)
- Manueller Test M-07 (Systembenachrichtigung) bestanden und eingetragen (#76)
- Manueller Test M-09 (echte E-Mail) als nicht durchgeführt dokumentiert (#80)
- Reflexion auf Stand 11.12.2026: Zahl der Tests, Absatz zum vertauschten Datum (#78)
- Testbericht auf Stand 12.12.2026: 413 Tests, Abdeckung mit `mail.py`, Funde aus M-08 und #74, Einschränkungen (#82)
- README: Einrichtung der E-Mail Schritt für Schritt (direkte Adresse der App-Passwörter, Adresse mit `@`, 16 Buchstaben ohne Leerzeichen); Hinweis zu „Port ist belegt“ (#84)
- Review #74: Datumsformat TT.MM.JJJJ an einer Stelle (`format_date`, `parse_date` in `model.py`) statt an fünf; Dokumente auf CR-03/CR-04 nachgezogen (Klassendiagramm mit `MailError`, `IMailer`, `FakeMailer`, Befehl `erinnern`; Architekturstil 2.6, ADR-004-Nachtrag, Coding-Standard, Testkonzept, Akzeptanztests: Stand, Abdeckung 54/54, M-01 bis M-03 als bestanden; Vision, Kontext, Zielzuordnung)
- Won't „Erinnerung per E-Mail“ (#70) durch CR-04 zurückgenommen (#72)
- README: Beispiel zu `todo liste` zeigt die Erinnerungszeile aus CR-03 (#72)
- Erinnerung per E-Mail als verworfene Alternative in ADR-007 und als Won't in der Priorisierung; Won't-Zeile „Erinnerungen / Benachrichtigungen“ an CR-03 angepasst, die noch im Widerspruch dazu stand (#70)
- Prioritäten in der Weboberfläche in Lila, Blau und Grau statt Rot und Gelb, weil Rot jetzt „fällig“ bedeutet (#68)
- Content-Security-Policy erlaubt Skripte und Abfragen vom eigenen Server (`script-src 'self'; connect-src 'self'`); ADR-006 entsprechend vermerkt (#68)
- CR-02 ehrlich eingeordnet: Die Bedienung im Browser ist eine Entscheidung des Entwicklers, keine schriftliche Vorgabe des Lehrenden (in Aufgabenstellung und Kursunterlagen nicht zu finden). Angepasst in Change Request, RB-05, Priorisierung, ADR-006 und Entwurfsprinzipien (#54)
- Veraltete Angaben auf Stand 09.12.2026 gebracht: Anzahl der Epics, User Stories und Anforderungen in der Übersicht, Spalte „Stand“ im Change Request, Nachweise in der NFR-Zuordnung, NFR-08 in der Priorisierung (#58)
- Traceability-Matrix auf Stand 10.12.2026: Regressionstests der Fehler #43, #45, #49 und #62 in den betroffenen Zeilen, Ergebnis des Benutzbarkeitstests bei NFR-03 (#66)

### Behoben
- Mail-Einstellungen: Eine Adresse ohne `@` in `TODO_MAIL_BENUTZER` oder `TODO_MAIL_AN` wird jetzt sofort verständlich gemeldet; vorher scheiterte der Versand mit „Connection unexpectedly closed“. Beendet der Mailserver die Verbindung, nennt die Meldung Adresse und App-Passwort als mögliche Ursache; gefunden beim Versuch, M-09 durchzuführen (#84)
- `todo-web`: Bei belegtem Port nennt die Meldung zuerst die Adresse der vielleicht schon laufenden Seite statt nur einen anderen Port (#84)
- Review #74: `TODO_MAIL_PORT` mit „²“ oder außerhalb 1–65535 und Zeilenumbrüche in den Mail-Einstellungen führten zu Abstürzen; jetzt verständliche Meldung
- Review #74: Webserver stürzte bei ungültiger Längenangabe (`Content-Length`) ab bzw. las bis zum Verbindungsabbruch; jetzt Status 400
- Review #74: `todo-web --port 70000` und Strg+C bei der Löschfrage zeigten englische Tracebacks
- Weboberfläche auf schmalen Bildschirmen: die ID stand unter ihrem Etikett statt daneben; beim Browsertest M-08 gefunden (#68)
- Weboberfläche: Die Frist ist jetzt ein Textfeld „Frist (TT.MM.JJJJ)“ statt des Datumsfelds des Browsers, das bei englischer Spracheinstellung Tag und Monat vertauschen ließ; gefunden im Benutzbarkeitstest (#62)

## [0.3.0] – 2026-12-09

Meilenstein: **Implementierung, Tests und CI**

### Hinzugefügt
- Projektgerüst `pyproject.toml` mit Einstiegspunkt `todo`, Entwicklungswerkzeugen und Messbereich für NFR-06 (#15)
- Coding-Standard in `docs/coding-standard.md`, geprüft mit ruff (#15)
- Domänenmodell `src/todo_manager/model.py` (Priority, Status, SortKey, Task mit Invarianten, TaskInfo, TaskCollection, Ausnahmen) mit Unit-Tests (#15)
- Datenzugriff (#18): `JsonTaskRepository` mit Schemaprüfung beim Laden und atomarem Speichern (NFR-02), `default_data_path()` mit `TODO_MANAGER_FILE`, `SystemClock`; Test-Doubles `InMemoryTaskRepository` und `FixedClock`; Tests inkl. simuliertem Abbruch beim Speichern und Vertragstests, die für Datei und Attrappe gleich gelten
- Geschäftslogik (#22): `TaskService` in `src/todo_manager/service.py` mit den Schnittstellen `ITaskRepository` und `IClock` (`typing.Protocol`, ADR-004); Sortierung als Tabelle `SortKey → Schlüsselfunktion` (Entwurf 4.3); Tests mit Attrappen für REQ-02 bis REQ-19 und ein Test, der die Abhängigkeitsumkehr (Entwurf 1.4) über die `import`-Zeilen prüft
- README: Abschnitte „Installation“ und „Tests und Code-Prüfung“
- Kommandozeile (#24): `CommandLineInterface` in `src/todo_manager/cli.py` mit den Befehlen `neu`, `bearbeiten`, `loeschen`, `status`, `liste`, `zeigen` (ADR-003), deutsche Hilfe mit Beispielen (NFR-03), Exit-Codes 0/1/2; `main()` in `src/todo_manager/__main__.py` als Composition Root. Das Programm startet jetzt mit `todo` oder `python -m todo_manager`.
- Tests der Kommandozeile entlang der Akzeptanzkriterien (`tests/unit/test_cli.py`) und Ende-zu-Ende-Tests über `main()` mit echter Datei (`tests/integration/test_main.py`, AK-11.1, AK-11.2)
- README: Abschnitt „Start und Bedienung“
- **Weboberfläche (CR-02, #26):** Bedienung im Browser mit modernem Design (Hell- und Dunkelmodus, auch auf schmalen Bildschirmen), gestartet mit `todo-web`. Neue Präsentationskomponente `web.py`, `web_views.py`, `web_main.py`, `static/style.css` mit `http.server` aus der Standardbibliothek (ADR-006). Nur über `127.0.0.1` erreichbar; Anfragen fremder Seiten werden abgelehnt. Geschäftslogik, Datenzugriff und Kommandozeile bleiben unverändert.
- Änderungsanforderung CR-02 mit Impact-Analyse; RB-05, NFR-03, NFR-05, NFR-06, A-02, REQ-09 angepasst; neu REQ-22, EP-05, US-13 mit AK-13.1 bis AK-13.4
- CI mit GitHub Actions (#28): `ruff`, `pytest` und Mindestabdeckung 80 % unter Windows und Ubuntu 24.04 (NFR-06, NFR-07, NFR-08)
- Performancetest für NFR-01: Liste mit 1.000 Aufgaben über Kommandozeile und Weboberfläche (#28)
- Tests der Weboberfläche (`tests/unit/test_web.py`) und Integrationstests mit echtem Server (`tests/integration/test_web_server.py`)
- Traceability-Matrix `docs/traceability.md` (#38): Ziele → Epics, jede Anforderung REQ-01 bis REQ-22 und NFR-01 bis NFR-08 bis Code und Test, jedes Modul zurück zur Anforderung, CR-01 und CR-02
- Impact-Analyse der Änderung CR-01 „Detailanzeige“ in `docs/change-request.md` (#10)
- Zustandsdiagramm für den Status einer Aufgabe im Detailentwurf (#10)
- Akzeptanzkriterien AK-01.6, AK-04.3, AK-06.2, AK-06.3, AK-11.2 (#10)
- Testdokumentation in `docs/testing/` (#31): Testkonzept (Teststufen, Testfallableitung, Endekriterien), Akzeptanztests (alle 38 Akzeptanzkriterien mit Tests für CLI und Web, manuelle Browsertests, Protokoll für den Benutzbarkeitstest NFR-03), Testbericht (Ergebnisse, Abdeckung, Nachweis NFR-01 bis NFR-08)
- Während der Entwicklung gefundene Fehler als Issues mit Label `bug` dokumentiert (#32 bis #36)
- Tests für bisher nicht abgedeckte Akzeptanzkriterien (#31): AK-13.1 und AK-13.2 (Browser → Kommandozeile) über echten Server, in der Weboberfläche AK-03.2, AK-04.3, AK-05.1, AK-08.1, AK-09.3; Start von `todo-web` (`tests/integration/test_web_main.py`, u. a. belegter Port); Regressionstest für die Referrer-Policy (#32)

### Geändert
- Architektur und Detailentwurf um die Weboberfläche ergänzt (CR-02, #29): Komponente Web im Komponentendiagramm, Browser im Verteilungsdiagramm, Schnittstellen- und Fehlerkonzept für beide Oberflächen, NFR-Zuordnung (NFR-03/04/05, RB-05 → ADR-006), ADD-Schritte, Abschnitt 2.5 „Bewährung bei CR-02“, Nachtrag in ADR-001; Klassendiagramm mit `WebInterface`, `Response`, `web_views`, Seitenübersicht, Sequenzdiagramm 2.6 „Aufgabe anlegen im Browser“, Entwurfsprinzipien und Selbstbewertung
- Entwurf: Regeln für Titel und Beschreibung sind jetzt Invarianten von `Task` statt privater Prüfungen im `TaskService`. Sie gelten damit auch beim Laden der Datei, ohne doppelt programmiert zu werden (DRY) (#10)
- REQ-13 präzisiert: jeder Statuswechsel ist erlaubt, auch zurück von „erledigt“ (#10)
- UC-02 um REQ-02/REQ-06 und Alternativszenario 2d ergänzt; Aktivitätsdiagramm UC-01 um die Prüfung der Beschreibung ergänzt und an die Prüfreihenfolge des Entwurfs angeglichen (#10)
- REQ-20 allen Use Cases zugeordnet, die Daten laden; NFR-04 nennt REQ-06; Formulierungen in NFR-03 und RB-01 (#10)
- ADR-005: Messbereich der Testabdeckung für NFR-06 festgelegt (ohne `cli.py`, `__main__.py`) (#10)
- Meldungen bei beschädigter Datendatei durchgängig deutsch, mit betroffener Aufgabe und Fundstelle; `"version": true` wird nicht mehr als Version 1 akzeptiert (#20)
- Tests nach Teststufen geordnet (`tests/unit/`), wie in Architektur 3.3 vorgesehen (#20)
- Architektur und Entwurf an den Code angeglichen: Composition Root, Herkunft von `TaskNotFoundError`, Separation of Concerns, `_collection_from_json`, `ValueError` von `TaskCollection.add` (#20)

### Behoben
- Weboberfläche: Bei erledigten Aufgaben waren auch die Knöpfe „Bearbeiten“ und „Löschen“ durchgestrichen; jetzt nur noch der Titel (#43, gefunden beim manuellen Browsertest)
- Weboberfläche unter Windows: Ein zweiter `todo-web` startete ohne die Meldung „Port belegt“ auf demselben Port, und Windows verteilte die Anfragen auf beide. Der Port wird jetzt exklusiv geöffnet (#45, gefunden beim manuellen Browsertest)
- Weboberfläche hing mit leerem Fenster, wenn Chrome eine Verbindung vorab öffnete. Verbindungen laufen jetzt in eigenen Threads; die Bearbeitung bleibt durch eine Sperre nacheinander (#49)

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
