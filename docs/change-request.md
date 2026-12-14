# Änderungen an den Anforderungen und Impact-Analyse

## Hinweis zur Änderungsanforderung des Lehrenden

Laut Projektaufgabe (Abschnitt 3, Punkt 6) war für den 13.11.2026 eine Änderungsanforderung des Lehrenden vorgesehen. Laut Nachricht von Prof. Dr. Petersen (Stud.IP) wird **keine** Änderungsanforderung gestellt; sie ist nicht Teil der Bewertung.

Um trotzdem zu zeigen, wie eine Änderung nachvollziehbar durch alle Artefakte gezogen wird (Lernziel LZ6), dokumentiert diese Datei eine **im Projekt selbst entstandene Änderung** (CR-01). Später kam mit **CR-02** eine zweite, ebenfalls im Projekt entstandene Änderung hinzu: die Bedienung im Browser. Danach folgten CR-03 und CR-04. **CR-05** zeigt den umgekehrten Fall: Eine Funktion (die E-Mail-Erinnerung aus CR-04) wird wieder entfernt, ebenso nachvollziehbar durch alle Artefakte.

## CR-01: Detailanzeige einer Aufgabe

| Feld | Inhalt |
|---|---|
| **ID** | CR-01 |
| **Datum** | 07.12.2026 |
| **Auslöser** | Beim Detailentwurf (Befehlsübersicht der CLI) fiel auf: Die Beschreibung einer Aufgabe (REQ-06) wird gespeichert, aber in keiner Anforderung angezeigt. Die Tabelle nach REQ-14 hat dafür keine Spalte. Der Nutzer könnte eine Beschreibung eingeben und nie wieder sehen. |
| **Art** | Ergänzung (fehlende Anforderung) |
| **Entscheidung** | Angenommen durch den Entwickler am 07.12.2026 |
| **Issue / PR** | [#7](https://github.com/zabihsediqi2000-lang/todo-manager/issues/7), [PR #8](https://github.com/zabihsediqi2000-lang/todo-manager/pull/8) |
| **Priorität** | Could (wie REQ-06, von dem sie abhängt) |

### Impact-Analyse

Welche Artefakte sind betroffen, und was ändert sich?

| Artefakt | Betroffen? | Änderung | Stand |
|---|---|---|---|
| Ziele ([01](requirements/01-vision-und-ziele.md)) | ja | Z-0 wird direkt durch US-12 unterstützt | erledigt |
| Epics ([03](requirements/03-epics-und-user-stories.md)) | ja | EP-03 um „einzelne Aufgaben im Detail nachlesen“ erweitert | erledigt |
| User Stories ([03](requirements/03-epics-und-user-stories.md)) | ja | neu: **US-12** mit AK-12.1 bis AK-12.3 | erledigt |
| Use Cases ([04](requirements/04-use-cases.md)) | ja | neu: **UC-09** (Diagramm und Vorlage), «include» UC-06 | erledigt |
| Funktionale Anforderungen ([05](requirements/05-funktionale-anforderungen.md)) | ja | neu: **REQ-21**; REQ-08 und REQ-20 zusätzlich UC-09/US-12 zugeordnet | erledigt |
| Qualitätsanforderungen ([06](requirements/06-nichtfunktionale-anforderungen.md)) | nein | Die Detailausgabe fällt unter NFR-04 (Fehlermeldung bei unbekannter ID) | – |
| Priorisierung ([07](requirements/07-priorisierung.md)) | ja | REQ-21 als Could mit Begründung | erledigt |
| Architektur ([03](architecture/03-komponenten-und-schnittstellen.md), [ADR-003](architecture/adr/ADR-003-argparse-fuer-die-kommandozeile.md)) | gering | neue Operation `get_task_info` in `ITaskService`; Befehl `zeigen` in ADR-003. Keine neue Komponente, keine neue Abhängigkeit, kein neuer ADR nötig | erledigt |
| Detailentwurf ([01](design/01-klassendiagramm.md)) | ja | `TaskService.get_task_info`, `CommandLineInterface._cmd_show` und `_format_details`; `TaskListItem` umbenannt in `TaskInfo`, weil es nicht mehr nur in der Liste vorkommt; Befehl `zeigen`, Format der Detailausgabe | erledigt |
| Datenmodell ([03](design/03-datenmodell.md)) | nein | Die Beschreibung ist bereits gespeichert | – |
| Code (`src/`) | ja | `service.py`, `cli.py`, `model.py` | erledigt (#22, #24) |
| Tests (`tests/`, `docs/testing/`) | ja | Unit-Test für `get_task_info`, Akzeptanztests zu AK-12.1 bis AK-12.3 | erledigt (`test_service.py`, `test_cli.py`, `test_web.py`; Akzeptanztests TC-30 bis TC-32, #31) |
| Traceability ([traceability.md](traceability.md)) | ja | Zeile für REQ-21 | erledigt (#38) |
| README (Bedienung) | ja | Befehl `zeigen` | erledigt (#24) |

**Bewertung:** Die Änderung ist klein und lokal. Dank der Schichtenarchitektur betrifft sie nur die Präsentation (neuer Befehl) und eine lesende Operation im Service. Datenzugriff, Datenformat und Architekturentscheidungen bleiben unverändert. Die Spalte „Stand“ wird bei den Meilensteinen fortgeschrieben (zuletzt am 09.12.2026).

## CR-02: Bedienung im Browser

| Feld | Inhalt |
|---|---|
| **ID** | CR-02 |
| **Datum** | 08.12.2026 |
| **Auslöser** | Wunsch des Entwicklers (08.12.2026): Die Anwendung soll im Browser laufen, mit modernem Design. Der Entwickler ging dabei davon aus, dass der Lehrende das erwartet. Eine schriftliche Vorgabe dazu gibt es nicht: Aufgabenstellung, Folien, Übungen und die Nachrichten des Lehrenden wurden am 09.12.2026 durchsucht. Die Änderung wird deshalb als **eigene Entscheidung** geführt. Bisher legte RB-05 ausdrücklich eine reine Kommandozeilenanwendung fest. |
| **Art** | Änderung einer Randbedingung (RB-05) und neue Anforderung (REQ-22) |
| **Entscheidung** | Angenommen am 08.12.2026. Die Kommandozeile bleibt erhalten; die Weboberfläche kommt als zweite Präsentationskomponente hinzu (Entscheidung des Entwicklers, siehe [ADR-006](architecture/adr/ADR-006-weboberflaeche-mit-http-server.md)). |
| **Issue / PR** | [#26](https://github.com/zabihsediqi2000-lang/todo-manager/issues/26), [PR #27](https://github.com/zabihsediqi2000-lang/todo-manager/pull/27) |
| **Priorität** | Must (Entscheidung des Entwicklers als Auftraggeber und Nutzer; siehe [Priorisierung](requirements/07-priorisierung.md)) |

### Impact-Analyse

**Kernaussage:** Weil die Architektur in Schichten aufgebaut ist und die Präsentation den `TaskService` nur über seine Operationen nutzt ([ADR-001](architecture/adr/ADR-001-schichtenarchitektur.md), [ADR-004](architecture/adr/ADR-004-schnittstellen-und-dependency-injection.md)), betrifft die Änderung **nur die Präsentationsschicht**. Geschäftslogik, Domain, Datenzugriff und Datenformat bleiben unverändert. Der vorhandene Code (`model.py`, `service.py`, `repository.py`, `clock.py`, `cli.py`, `__main__.py`) wird nicht angefasst.

| Artefakt | Betroffen? | Änderung | Stand |
|---|---|---|---|
| Vision ([01](requirements/01-vision-und-ziele.md)) | gering | Zielgruppe: Bedienung im Browser oder über die Kommandozeile | erledigt |
| Epics und User Stories ([03](requirements/03-epics-und-user-stories.md)) | ja | neu: **EP-05**, **US-13** mit AK-13.1 bis AK-13.4; AK-01 bis AK-12 gelten auch im Browser | erledigt |
| Use Cases ([04](requirements/04-use-cases.md)) | nein | Die Use Cases beschreiben Ziele und Abläufe unabhängig von der Oberfläche | – |
| Funktionale Anforderungen ([05](requirements/05-funktionale-anforderungen.md)) | ja | neu: **REQ-22**; REQ-09 um die Bestätigung per Schaltfläche ergänzt | erledigt |
| Qualitätsanforderungen, Randbedingungen ([06](requirements/06-nichtfunktionale-anforderungen.md)) | ja | **RB-05** geändert; **NFR-03** (Usability-Test in der Weboberfläche), **NFR-05** (nur `127.0.0.1`, fremde Anfragen ablehnen), **NFR-06** (Messbereich ohne beide Oberflächen), Annahme **A-02** | erledigt |
| Priorisierung ([07](requirements/07-priorisierung.md)) | ja | REQ-22 als Must; Won't-Liste angepasst | erledigt |
| Architekturentscheidungen | ja | neu: **ADR-006**. ADR-003 (argparse) gilt weiter für die CLI | erledigt |
| Architekturstil, Komponenten, NFR-Zuordnung ([architecture/](architecture/)) | ja | neue Komponente **Web** im Komponentendiagramm; Browser im Verteilungsdiagramm; Zuordnung NFR-03/04/05 und RB-05 → ADR-006; ADD-Schritte 5 und 7; Nachtrag in ADR-001 | erledigt (#29) |
| Detailentwurf ([design/](design/)) | ja | Klassen `WebInterface`, `Response`; Seiten in `web_views.py`; Sequenzdiagramm „Aufgabe anlegen im Browser“; Entwurfsprinzipien und Selbstbewertung | erledigt (#29) |
| Datenmodell ([03](design/03-datenmodell.md)) | nein | gleiche Datei, gleiches Format | – |
| Code (`src/`) | ja | neu: `web.py`, `web_views.py`, `web_main.py`, `static/style.css`; Einstiegspunkt `todo-web` in `pyproject.toml` | erledigt |
| Tests (`tests/`) | ja | neu: `tests/unit/test_web.py` (entlang AK-01 bis AK-12), `tests/integration/test_web_server.py` (echter Server, Sicherheit) | erledigt |
| Akzeptanztests, Testbericht (`docs/testing/`) | ja | Akzeptanztests zu AK-13.x; Usability-Test NFR-03 in der Weboberfläche | Akzeptanztests TC-35 bis TC-38 (#31) und Browsertests M-01 bis M-06 (#48) erledigt; Benutzbarkeitstest NFR-03: Durchgang 1 nicht erfüllt (#62), Durchgang 2 am 13.12.2026 erfüllt (#86) |
| Traceability ([traceability.md](traceability.md)) | ja | Zeilen für REQ-22 und US-13 | erledigt (#38) |
| README | ja | Start im Browser | erledigt |

**Bewertung:** Die Änderung ist groß für den Nutzer (neue Bedienung), aber klein für den Code: eine neue Komponente in der obersten Schicht, keine Änderung an den unteren Schichten. Das bestätigt die Entscheidung für die Schichtenarchitektur (QS-1, Wartbarkeit).

## CR-03: Dringende Aufgaben hervorheben und erinnern

| Feld | Inhalt |
|---|---|
| **ID** | CR-03 |
| **Datum** | 10.12.2026 |
| **Auslöser** | Wunsch des Entwicklers (10.12.2026): Die Weboberfläche soll ansprechender und unverwechselbar aussehen, mit verschiedenen Farben. Fällige Aufgaben sollen rot markiert werden, und man soll an sie erinnert werden. Erledigte Aufgaben wie „Zimmer aufräumen“ sollen einen grünen Haken bekommen. Auf Rückfrage gewählt: **abgestuft** (überfällig und heute fällig rot, in den nächsten 3 Tagen gelb) und **beides** als Erinnerung (Hinweis im Programm und Systembenachrichtigung). |
| **Art** | Neue Anforderungen (REQ-23 bis REQ-26), Änderung einer Qualitätsanforderung (NFR-05) und einer Architekturentscheidung (ADR-006, Punkt „kein JavaScript“) |
| **Entscheidung** | Angenommen am 10.12.2026 (Entscheidung des Entwicklers, siehe [ADR-007](architecture/adr/ADR-007-javascript-fuer-systembenachrichtigungen.md)) |
| **Issue / PR** | [#68](https://github.com/zabihsediqi2000-lang/todo-manager/issues/68) |
| **Priorität** | REQ-23 bis REQ-25 Should, REQ-26 Could (siehe [Priorisierung](requirements/07-priorisierung.md)) |

### Impact-Analyse

**Kernaussage:** Die Regeln „heute fällig“, „bald fällig“ und „fällig“ gehören zur Geschäftslogik und stehen deshalb neben „überfällig“ in der Domain (`Task.urgency`). Der Service liefert sie über `TaskInfo` und die neue Übersicht `TaskOverview` an beide Oberflächen. Datenzugriff und Datenformat bleiben unverändert. Die einzige grundsätzliche Änderung ist eine kleine eigene JavaScript-Datei für die Systembenachrichtigung (ADR-007).

| Artefakt | Betroffen? | Änderung | Stand |
|---|---|---|---|
| Glossar ([README](requirements/README.md)) | ja | neu: „Heute fällig“, „Bald fällig“, „Fällig“ | erledigt |
| Epics und User Stories ([03](requirements/03-epics-und-user-stories.md)) | ja | EP-03 erweitert; neu: **US-14** (AK-14.1 bis AK-14.6), **US-15** (AK-15.1 bis AK-15.5) | erledigt |
| Use Cases ([04](requirements/04-use-cases.md)) | ja | neu: **UC-10** „An fällige Aufgaben erinnern“; UC-05 Schritt 3 ergänzt | erledigt |
| Funktionale Anforderungen ([05](requirements/05-funktionale-anforderungen.md)) | ja | neu: **REQ-23** bis **REQ-26** | erledigt |
| Qualitätsanforderungen ([06](requirements/06-nichtfunktionale-anforderungen.md)) | ja | **NFR-05**: nur eigene Dateien laden und ausführen; Benachrichtigungen entstehen lokal | erledigt |
| Priorisierung ([07](requirements/07-priorisierung.md)) | ja | REQ-23 bis REQ-25 Should, REQ-26 Could, mit Begründung | erledigt |
| Architekturentscheidungen | ja | neu: **ADR-007**; Statusvermerk in ADR-006 | erledigt |
| Detailentwurf ([design/](design/)) | ja | Klassendiagramm: `Urgency`, `TaskOverview`, `Task.urgency`, `TaskInfo.of`, `TaskService.get_overview`, Route `/erinnerungen`; Entwurfsprinzipien (JavaScript nicht mehr „weggelassen“) | erledigt |
| Datenmodell ([03](design/03-datenmodell.md)) | nein | Die Dringlichkeit wird jedes Mal aus Frist, Status und Datum berechnet und nicht gespeichert | – |
| Code (`src/`) | ja | `model.py`, `service.py`, `cli.py`, `web.py`, `web_views.py`, `static/style.css`; neu: `static/erinnerung.js` | erledigt |
| Tests (`tests/`) | ja | neue Tests in `test_model.py`, `test_service.py`, `test_web.py`, `test_cli.py`; angepasst: drei Tests, deren erwartete Ausgabe sich bewusst geändert hat (Erinnerungszeile, relative Frist, Haken) | erledigt |
| Akzeptanztests (`docs/testing/`) | ja | TC-39 bis TC-49; manuelle Tests M-07 (Systembenachrichtigung) und M-08 (Darstellung) | erledigt (M-07 am 10.12.2026 bestanden) |
| Testbericht ([03](testing/03-testbericht.md)) | ja | Zahlen und CI-Ergebnis | erledigt (Testbericht Stand 12.12.2026, #82, #84) |
| Traceability ([traceability.md](traceability.md)) | ja | Zeilen für REQ-23 bis REQ-26, US-14, US-15 | erledigt |
| README, CHANGELOG | ja | Abschnitt zu Farben und Erinnerung | erledigt |

**Bewertung:** Die Änderung betrifft alle drei Schichten, aber jede nur mit einer kleinen, klar abgegrenzten Ergänzung: Domain (eine Regel), Service (eine Operation), Präsentation (Darstellung). Weil die Regel in der Domain steht, zeigen CLI und Weboberfläche dieselbe Zahl fälliger Aufgaben (DRY). Der Preis ist ADR-007: Die Systembenachrichtigung braucht JavaScript und erscheint nur, solange `todo-web` läuft und die Seite geöffnet ist. Ohne JavaScript funktioniert weiterhin alles, nur ohne Pop-up.

## CR-04: Erinnerung per E-Mail

> **Aufgehoben am 14.12.2026 durch [CR-05](#cr-05-erinnerung-per-e-mail-entfernen).** Der folgende Abschnitt beschreibt den damaligen Stand und bleibt als Nachweis unverändert stehen.

| Feld | Inhalt |
|---|---|
| **ID** | CR-04 |
| **Datum** | 10.12.2026 |
| **Auslöser** | Wunsch des Entwicklers (10.12.2026): Die Erinnerung soll auch per E-Mail kommen. Die Mail war am selben Tag zunächst bewusst als Won't eingestuft worden (#70, wegen NFR-05, Zugangsdaten und Zeitrahmen). Nach erneuter Nachfrage hat sich der Entwickler entschieden, sie **sofort** umzusetzen, und nimmt die Änderung von NFR-05 bewusst in Kauf. |
| **Art** | Neue Anforderungen (REQ-27, REQ-28), Änderung einer Qualitätsanforderung (NFR-05) und einer Priorisierung (Won't zurückgenommen) |
| **Entscheidung** | Angenommen am 10.12.2026 (Entscheidung des Entwicklers, siehe [ADR-008](architecture/adr/ADR-008-e-mail-mit-smtplib.md)) |
| **Issue / PR** | [#72](https://github.com/zabihsediqi2000-lang/todo-manager/issues/72) |
| **Priorität** | Could (siehe [Priorisierung](requirements/07-priorisierung.md)) |

### Impact-Analyse

**Kernaussage:** Der Versand ist eine neue Komponente der Datenzugriffs-/Infrastrukturschicht (`SmtpMailer`) hinter einer neuen Schnittstelle `IMailer`, genau wie Datei (`ITaskRepository`) und Uhr (`IClock`). Welche Aufgaben fällig sind, liefert schon `get_overview` aus CR-03; neu im Service ist nur das Zusammenstellen der E-Mail. Datenformat und Weboberfläche bleiben unverändert.

| Artefakt | Betroffen? | Änderung | Stand |
|---|---|---|---|
| Glossar ([README](requirements/README.md)) | ja | neu: „Mail-Einstellungen“ | erledigt |
| Epics und User Stories ([03](requirements/03-epics-und-user-stories.md)) | ja | neu: **US-16** mit AK-16.1 bis AK-16.5 (EP-03) | erledigt |
| Use Cases ([04](requirements/04-use-cases.md)) | ja | UC-10: Auslöser `todo erinnern --mail`, Alternativen 3b/3b1, neuer sekundärer Akteur **Mailserver** | erledigt |
| Funktionale Anforderungen ([05](requirements/05-funktionale-anforderungen.md)) | ja | neu: **REQ-27**, **REQ-28** | erledigt |
| Qualitätsanforderungen ([06](requirements/06-nichtfunktionale-anforderungen.md)) | ja | **NFR-05**: Ausnahme für die ausdrücklich aufgerufene E-Mail | erledigt |
| Priorisierung ([07](requirements/07-priorisierung.md)) | ja | REQ-27/28 Could; Won't „Erinnerung per E-Mail“ (#70) zurückgenommen, Begründung bleibt nachvollziehbar | erledigt |
| Architektur ([architecture/](architecture/)) | ja | neu: **ADR-008**; Komponente SmtpMailer; QS-4 angepasst; Vermerk in ADR-007 | erledigt |
| Detailentwurf ([design/](design/)) | ja | Klassendiagramm: `IMailer`, `SmtpMailer`, `MailSettings`, `send_reminder`, Befehl `erinnern` | erledigt |
| Datenmodell ([03](design/03-datenmodell.md)) | nein | Mail-Einstellungen sind keine Aufgabendaten und stehen nicht in `tasks.json` | – |
| Code (`src/`) | ja | neu: `mail.py`; `service.py` (`IMailer`, `send_reminder`), `cli.py` (Befehl `erinnern`), `__main__.py` (Verdrahtung) | erledigt |
| Tests (`tests/`) | ja | Attrappe `FakeMailer`; Tests für Service, CLI und `SmtpMailer` ohne echtes Netzwerk; Abdeckung `mail.py` 100 % | erledigt |
| Akzeptanztests, Traceability, README, CHANGELOG | ja | TC-50 bis TC-54; manueller Test M-09 (echte E-Mail); Einrichtung und Aufgabenplanung in der README | erledigt; M-09 nicht durchgeführt (Zugangsdaten nötig, siehe Akzeptanztests) |

**Bewertung:** Fachlich klein, weil CR-03 die Regel „fällig“ schon bereitstellt. Architektonisch die erste Verbindung nach außen; sie liegt wie Datei und Uhr hinter einer Schnittstelle, deshalb bleibt die Geschäftslogik ohne Netzwerk testbar. Der eigentliche Preis ist die Änderung von NFR-05 und die Verantwortung für Zugangsdaten (ADR-008).

## CR-05: Erinnerung per E-Mail entfernen

| Feld | Inhalt |
|---|---|
| **ID** | CR-05 |
| **Datum** | 14.12.2026 |
| **Auslöser** | Entscheidung des Projektverantwortlichen am 14.12.2026 nach einer strengen Probe-Begutachtung des Projekts: Die Erinnerung per E-Mail aus [CR-04](#cr-04-erinnerung-per-e-mail) wird vollständig entfernt, zusammen mit dem Befehl `todo erinnern`, der nur für sie eingebaut wurde. |
| **Gründe** | 1. Die Funktion wurde nie mit einem echten Mailserver geprüft: Der manuelle Test M-09 ist nicht durchgeführt. 2. Sie war nur Could (REQ-27, REQ-28), und laut Projektaufgabe ist das Ziel nicht ein möglichst großer Funktionsumfang. 3. Sie war die einzige Funktion, die Daten an einen anderen Rechner sendet (Ausnahme in NFR-05). 4. Die Einrichtung ist aufwendig (Umgebungsvariablen, bei Gmail Bestätigung in zwei Schritten und App-Passwort). |
| **Art** | Streichung von Anforderungen (US-16, REQ-27, REQ-28), Rücknahme der Ausnahme in einer Qualitätsanforderung (NFR-05) und Aufhebung einer Architekturentscheidung (ADR-008) |
| **Entscheidung** | Angenommen am 14.12.2026 (Entscheidung des Projektverantwortlichen) |
| **Issue / PR** | [#110](https://github.com/zabihsediqi2000-lang/todo-manager/issues/110) |
| **Priorität** | REQ-27 und REQ-28 jetzt Won't (siehe [Priorisierung](requirements/07-priorisierung.md)) |

### Impact-Analyse

**Kernaussage:** Der Versand lag wie Datei und Uhr hinter einer Schnittstelle ([ADR-004](architecture/adr/ADR-004-schnittstellen-und-dependency-injection.md)), und CR-04 hatte bestehenden Code nur ergänzt. Deshalb lässt er sich ebenso sauber wieder entfernen: Gelöscht werden `mail.py` und genau die Ergänzungen aus CR-04. Weboberfläche, Repository, Uhr und Datenformat bleiben unverändert. Erhalten bleiben aus CR-03 der Erinnerungshinweis in `todo liste` und im Browser (REQ-25) und die Systembenachrichtigung im Browser (REQ-26). Gestrichene Nummern (US-16, AK-16.1 bis AK-16.5, REQ-27, REQ-28, TC-50 bis TC-54, M-09) werden nicht neu vergeben.

| Artefakt | Betroffen? | Änderung | Stand |
|---|---|---|---|
| Vision, Kontext ([01](requirements/01-vision-und-ziele.md), [02](requirements/02-stakeholder-und-kontext.md)) | ja | Ausnahme für die E-Mail und Mailserver als Nachbarsystem entfernt | erledigt |
| Glossar ([README](requirements/README.md)) | ja | „Mail-Einstellungen“ entfernt | erledigt |
| Epics und User Stories ([03](requirements/03-epics-und-user-stories.md)) | ja | **US-16** gestrichen, AK-16.1 bis AK-16.5 entfallen; EP-03 wieder ohne E-Mail | erledigt |
| Use Cases ([04](requirements/04-use-cases.md)) | ja | UC-10 wieder ohne `--mail`, ohne Alternativen 3b/3b1 und ohne Akteur Mailserver; Use-Case-Diagramm neu erzeugt | erledigt |
| Funktionale Anforderungen ([05](requirements/05-funktionale-anforderungen.md)) | ja | **REQ-27** und **REQ-28** gestrichen | erledigt |
| Qualitätsanforderungen ([06](requirements/06-nichtfunktionale-anforderungen.md)) | ja | **NFR-05** wieder ohne Ausnahme: keine Verbindung zu anderen Rechnern | erledigt |
| Priorisierung ([07](requirements/07-priorisierung.md)) | ja | REQ-27 und REQ-28 Won't; Won't-Eintrag „Erinnerung per E-Mail“ mit Verlauf (#70, CR-04, CR-05) | erledigt |
| Architektur ([architecture/](architecture/)) | ja | **ADR-008** aufgehoben (bleibt als Nachweis erhalten); Komponente SmtpMailer und Schnittstelle IMailer entfernt; Komponenten- und Verteilungsdiagramm ohne Mailserver; QS-4 und NFR-Zuordnung wieder ohne Ausnahme; Vermerke in ADR-004 und ADR-007; Architekturstil 2.6 | erledigt |
| Detailentwurf ([design/](design/)), Coding-Standard | ja | Klassendiagramm ohne `IMailer`, `SmtpMailer`, `MailSettings`, `MailError`, `FakeMailer`, `send_reminder` und Befehl `erinnern`; Sequenzdiagramm „Erinnerung per E-Mail“ entfallen; Beispiele in CS-09 und CS-14 | erledigt |
| Datenmodell ([03](design/03-datenmodell.md)) | nein | Die E-Mail hat nie etwas in `tasks.json` gespeichert | – |
| Code (`src/`) | ja | `mail.py` gelöscht; die Ergänzungen aus CR-04 in `service.py`, `model.py`, `cli.py` und `__main__.py` entfernt | erledigt |
| Tests (`tests/`) | ja | `test_mail.py` (32 Tests) und Attrappe `FakeMailer` gelöscht; 14 Tests zu AK-16.x in `test_service.py`, `test_cli.py` und `test_main.py` entfernt; 426 → 380 Tests, Abdeckung der Kernlogik weiter 100 % | erledigt |
| Testkonzept, Akzeptanztests, Testbericht ([testing/](testing/)) | ja | TC-50 bis TC-54 und M-09 entfallen; Zahlen im Testbericht | erledigt |
| Traceability ([traceability.md](traceability.md)) | ja | REQ-27 und REQ-28 gestrichen, Zeile für `mail.py` entfernt, Zeile für CR-05 | erledigt |
| README, CHANGELOG, CLAUDE.md, KI-Nutzung | ja | Abschnitt „Erinnerung per E-Mail“ und Befehl `erinnern` aus der README entfernt; Eintrag im CHANGELOG; Regel zu Zugangsdaten in CLAUDE.md angepasst; Eintrag in der KI-Nutzung | erledigt |

**Bewertung:** Das Entfernen war so lokal wie das Hinzufügen: Im Code wurden 349 Zeilen gelöscht, davon 203 in `mail.py`, und keine andere Regel und keine andere Oberfläche musste angepasst werden ([Architekturstil 2.6](architecture/02-architekturstil.md#26-bewährung-bei-den-änderungen-cr-04-und-cr-05)). NFR-05 gilt wieder ohne Ausnahme; damit entfallen auch die Verantwortung für Zugangsdaten und der offene Test M-09. Der Preis: Eine Erinnerung erscheint nur, solange der Nutzer das Programm benutzt (`todo liste`) oder die Seite im Browser geöffnet hat (Won't „Erinnerungen bei geschlossenem Programm“ in der [Priorisierung](requirements/07-priorisierung.md)).
