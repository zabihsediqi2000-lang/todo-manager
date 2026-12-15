# 3 Testbericht

Ergebnis der Tests nach dem [Testkonzept](01-testkonzept.md). Der Bericht wird bei jedem Meilenstein fortgeschrieben.

## 3.1 Testumgebung

| Merkmal | Wert |
|---|---|
| Datum | 15.12.2026 |
| Stand | Endstand für den Tag `v1.0` (15.12.2026): Pull Request zu Issue #127 (Branch `docs/ki-nutzung-zusammenfassung`) auf Basis von `main` `0e64466`. Seit dem vorherigen Tag-Stand vom 14.12.2026 (`e186458`) hat CR-05 (#110) die Erinnerung per E-Mail aus CR-04 und den Befehl `todo erinnern` entfernt; dazu kamen zwei Tests für seltene Fehlerfälle, die Messung des ganzen Codes mit Zweigen (3.3), die Wiederholung der Browsertests (3.6) und der Benutzbarkeitstest der Kommandozeile (3.5). Das übrige Verhalten ist seit #84 gleich |
| Betriebssystem | Windows 11 Home (lokal); in GitHub Actions `windows-latest` und Ubuntu 24.04.5 LTS |
| Python | 3.12.10 (lokal und CI Windows), 3.12.16 (CI Ubuntu) |
| Werkzeuge | pytest 9.2.0, pytest-cov 7.1.0 (Coverage.py 7.18.0), ruff 0.17.6 |
| CI | GitHub Actions, `.github/workflows/ci.yml` (#28, PR #40); läuft bei jedem Push und Pull Request |

## 3.2 Ergebnis der automatisierten Tests

| Umgebung | Ergebnis |
|---|---|
| Windows 11, lokal | 382 passed in 8.48s (`pytest --cov`) |
| GitHub Actions, Ubuntu 24.04 | 382 passed in 8.14s (CI-Lauf des Pull Requests #115, Commit `a6c0632`); `ruff check` und `ruff format --check` ohne Befund; Abdeckung Kernlogik 100 % |
| GitHub Actions, Windows | 382 passed in 8.63s (CI-Lauf des Pull Requests #115, Commit `a6c0632`); `ruff check` und `ruff format --check` ohne Befund; Abdeckung Kernlogik 100 % |

| Datei | Stufe | Tests (mit Parametrisierung) | Ergebnis |
|---|---|---|---|
| `tests/unit/test_model.py` | Unit | 81 | bestanden |
| `tests/unit/test_service.py` | Unit | 61 | bestanden |
| `tests/unit/test_repository.py` | Unit (inkl. Vertragstests mit echter Datei) | 53 | bestanden |
| `tests/unit/test_cli.py` | Unit (Präsentation) | 74 | bestanden |
| `tests/unit/test_web.py` | Unit (Präsentation) | 84 | bestanden |
| `tests/integration/test_main.py` | Integration / System (Kommandozeile, eigener Prozess) | 5 | bestanden |
| `tests/integration/test_web_server.py` | Integration / System (echter Server, HTTP) | 13 | bestanden |
| `tests/integration/test_web_main.py` | System (Start von `todo-web`) | 8 | bestanden |
| `tests/integration/test_performance.py` | System (Antwortzeit, NFR-01) | 3 | bestanden |
| **Summe** | | **382** | **0 fehlgeschlagen** |

**Akzeptanztests:** 49 von 49 Testfällen bestanden; TC-50 bis TC-54 sind durch CR-05 entfallen ([Akzeptanztests 2.1](02-akzeptanztests.md#21-automatisierte-akzeptanztests)). Von den manuellen Tests ([Akzeptanztests 2.2](02-akzeptanztests.md#22-manuelle-abnahmetests-im-browser)) sind M-01 bis M-06 am 09.12.2026 und M-07 und M-08 am 10.12.2026 bestanden; M-09 (echte E-Mail) war nicht durchgeführt und ist durch CR-05 entfallen. Dabei wurden die Fehler #43 und #45 gefunden, bei der Vorbereitung des Benutzbarkeitstests außerdem #49, bei M-08 zwei Darstellungsfehler; alle sind behoben. Am 14.12.2026 wurden M-02 bis M-06 und M-08 auf dem Stand nach CR-05 wiederholt, weil die erste Durchführung überwiegend von der KI stammte. Alle sind bestanden, neue Fehler wurden nicht gefunden; nur den Knopf „Erinnerungen aktivieren“ zeigte der Browser der Claude-App in M-08 nicht, weil er Benachrichtigungen blockiert. Selbst durchgeführt hat der Projektverantwortliche damit M-01, M-02, M-03, M-05 und M-07; M-04, M-06 und M-08 stammen weiter von Claude. Der Benutzbarkeitstest (NFR-03) hat im ersten Durchgang am 09.12.2026 das Problem [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62) gefunden; der zweite Durchgang am 13.12.2026 war erfolgreich (siehe 3.5). Der dritte Durchgang am 15.12.2026 für die Kommandozeile hat nur eine unabhängige Person; die übrigen fünf kannten den Befehl vorher oder das lässt sich nicht ausschließen (siehe 3.5).

## 3.3 Testabdeckung

**Kernlogik (NFR-06, Messbereich laut `pyproject.toml`):** nur mit den Unit-Tests gemessen (`pytest tests/unit --cov`):

| Modul | Anweisungen | nicht ausgeführt | Abdeckung |
|---|---|---|---|
| `model.py` | 171 | 0 | 100 % |
| `service.py` | 72 | 0 | 100 % |
| `repository.py` | 107 | 0 | 100 % |
| `clock.py` | 4 | 0 | 100 % |
| **Kernlogik** | **354** | **0** | **100 %** (gefordert ≥ 80 %) |

**Gesamter Code mit Zweigen** (zur Information; NFR-06 verlangt nur die Kernlogik): alle 382 Tests, nichts ausgelassen, Windows 11, 15.12.2026, Befehl `pytest --cov --cov-config=tests/coverage-gesamt.ini`. Ein **Zweig** ist ein möglicher Weg an einer Verzweigung: Ein „wenn … sonst …“ hat zwei Zweige, und gezählt wird, ob die Tests beide durchlaufen.

| Modul | Anweisungen | nicht ausgeführt | Zweige | nicht durchlaufen | Abdeckung |
|---|---|---|---|---|---|
| `model.py` | 171 | 0 | 38 | 0 | 100 % |
| `service.py` | 72 | 0 | 14 | 0 | 100 % |
| `repository.py` | 107 | 0 | 26 | 0 | 100 % |
| `clock.py` | 4 | 0 | 0 | 0 | 100 % |
| `cli.py` | 157 | 0 | 14 | 0 | 100 % |
| `__main__.py` | 13 | 1 | 2 | 1 | 87 % |
| `web.py` | 200 | 0 | 34 | 1 | 99 % |
| `web_views.py` | 119 | 0 | 20 | 0 | 100 % |
| `web_main.py` | 39 | 1 | 6 | 1 | 96 % |
| **Gesamt** | **882** | **2** | **154** | **3** | **99 %** |

`__init__.py` enthält keine Anweisungen. Die Abdeckung zählt Anweisungen und Zweige zusammen (gesamt 1.031 von 1.036, also 99,5 %).

Übrig bleiben drei Stellen. Sie sind bewusst nicht weiter getestet:

- `__main__.py` Zeile 46 und `web_main.py` Zeile 94: `sys.exit(main())` unter `if __name__ == "__main__":` läuft nur, wenn die Datei als Programm gestartet wird. Die Tests rufen `main()` direkt auf. Dadurch fehlt je eine Anweisung und je ein Zweig.
- `web.py` Zeile 506: Unter Windows wird der Port exklusiv belegt (#45), unter Linux nicht. Gemessen wurde unter Windows; den anderen Weg führen dieselben Tests in der CI unter Ubuntu aus.

Zwei weitere Stellen waren bis zum 15.12.2026 offen und sind seit #114 durch Tests abgedeckt: Das Speichern scheitert schon beim Anlegen der Zwischendatei (`test_abort_while_saving_keeps_old_file_nfr_02[mkstemp]`), und der Browser kündigt ein zu großes Formular an, schickt aber weniger (`test_too_large_form_that_ends_early_is_rejected`).

Die Messung mit Zweigen verlangsamt das Programm. Der Zeittest zu NFR-01 bestand dabei am 15.12.2026 in drei von drei Läufen; am 14.12.2026 war er unter derselben Messung in 3 von etwa 13 Läufen gescheitert. Maßgeblich für NFR-01 ist der Lauf ohne diese Messung (3.5).

**Coding-Standard (NFR-07):** `ruff check .` → `All checks passed!`; `ruff format --check src tests` → keine Abweichung.

**Installation nach README (Checkliste der Projektaufgabe 6.1):** Am 13.12.2026 wurde das Repository frisch von GitHub geklont und genau nach den Schritten im README installiert (`py -3.12 -m venv .venv`, Aktivieren, `pip install -e ".[dev]"`). Danach liefen `todo neu`, `todo liste`, `todo zeigen`, `todo-web --help`, `pytest` (426 bestanden, Stand vor CR-05) und `ruff check .` (ohne Befund) fehlerfrei.

## 3.4 Gefundene Fehler

Alle Fehler wurden durch einen Regressionstest abgesichert. Die meisten wurden während der Entwicklung gefunden und **vor** der Übernahme in `main` behoben. Ausnahmen sind #36 (Code-Review), #43, #45, #49 und #62 (manuelle Tests und Benutzbarkeitstest) sowie die Funde der Gesamtdurchsicht #74 und des Versuchs, M-09 durchzuführen (#84); sie wurden nach dem Merge gefunden. Fehler aus Tests sind als Issue mit Label `bug` dokumentiert; die zwei Darstellungsfehler aus M-08 und die Funde aus #74 wurden im jeweiligen Pull Request behoben und stehen dort und im CHANGELOG. Die Regressionstests zu den Fehlern im Mailversand (#74, #84) sind mit CR-05 zusammen mit dem Mailversand entfallen.

| Issue | Fehler | Gefunden durch | Ursache | Behoben in | Regressionstest |
|---|---|---|---|---|---|
| [#32](https://github.com/zabihsediqi2000-lang/todo-manager/issues/32) | Weboberfläche lehnte die **eigenen** Formulare mit 403 ab | manueller Test im Browser | `Referrer-Policy: no-referrer` → Browser sendet `Origin: null` | PR #27 | `test_pages_are_utf8_with_security_headers`, `test_post_from_own_page_is_accepted` |
| [#33](https://github.com/zabihsediqi2000-lang/todo-manager/issues/33) | `"j" \| todo loeschen 1` brach trotz „j“ ab | manueller Test in PowerShell | PowerShell stellt ein Byte-Order-Mark voran | PR #25 | `test_delete_ignores_whitespace_and_bom_around_j` |
| [#34](https://github.com/zabihsediqi2000-lang/todo-manager/issues/34) | Fehlerseite 413/403 kam unter Windows nicht an | Integrationstest mit echtem Server (sporadisch) | Antwort ohne den Inhalt der Anfrage zu lesen | PR #27 | `test_too_large_form_is_rejected`, `test_post_from_foreign_page_is_rejected_ak_13_4` |
| [#35](https://github.com/zabihsediqi2000-lang/todo-manager/issues/35) | Kurzhilfe bei Syntaxfehler auf stdout statt stderr | Unit-Test | `print_usage()` schreibt standardmäßig nach stdout | PR #25 | `test_syntax_errors_return_exit_code_2_and_write_to_err` |
| [#36](https://github.com/zabihsediqi2000-lang/todo-manager/issues/36) | Datei mit `"version": true` wurde als Version 1 geladen | Code-Review | `bool` ist in Python eine Unterklasse von `int` | PR #21 | `test_repository.py`, Fälle „Version ist bool“, „next_id ist bool“ |
| [#43](https://github.com/zabihsediqi2000-lang/todo-manager/issues/43) | Bei erledigten Aufgaben waren auch „Bearbeiten“ und „Löschen“ durchgestrichen | manueller Browsertest (09.12.2026) | CSS-Regel traf alle Links der Zeile statt nur den Titel | PR #44 | `test_done_task_strikes_through_only_title_not_buttons` |
| [#45](https://github.com/zabihsediqi2000-lang/todo-manager/issues/45) | Unter Windows liefen mehrere `todo-web` unbemerkt auf demselben Port; Änderung und Anzeige landeten bei verschiedenen Kopien (im Test: Status ließ sich scheinbar nicht setzen) | manueller Browsertest (09.12.2026) | `HTTPServer` setzt `SO_REUSEADDR`; das erlaubt unter Windows mehrere Prozesse auf einem Port. Der alte Test blockierte den Port mit einem einfachen Socket und erkannte das nicht | PR #46 | `test_second_todo_web_on_same_port_is_rejected` |
| [#49](https://github.com/zabihsediqi2000-lang/todo-manager/issues/49) | Weboberfläche hing (leeres Fenster, lädt endlos) | Vorbereitung des Benutzbarkeitstests (09.12.2026) | Chrome öffnet Verbindungen vorab, ohne etwas zu schicken; der Server wartete auf diese Verbindung und nahm keine andere an | PR #50 | `test_open_idle_connection_does_not_block_other_requests` |
| [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62) | Frist „15.01.2027“ wurde als 01.12.2027 gespeichert | Benutzbarkeitstest NFR-03, Person 3 (09.12.2026) | Datumsfeld `type=date` richtet sein Format nach der Sprache des Browsers (Englisch: `mm/dd/yyyy`); ein vertauschtes Datum ist oft trotzdem gültig und fällt nicht auf | PR #63 | `test_due_field_asks_for_german_format_not_browser_date_field`, `test_due_typed_as_day_month_year_is_stored_correctly` |
| [#68](https://github.com/zabihsediqi2000-lang/todo-manager/issues/68) (M-08) | Knopf „Erinnerungen aktivieren“ war sichtbar, obwohl er versteckt sein sollte; auf schmalen Bildschirmen rutschte die ID unter ihr Etikett | manueller Test M-08 (10.12.2026) | CSS `display: inline-flex` hob `hidden` auf; zu schmale ID-Spalte | PR #69 | `test_activate_button_is_hidden_until_script_runs`; Darstellung erneut im Browser geprüft |
| [#74](https://github.com/zabihsediqi2000-lang/todo-manager/issues/74) | Absturz bei `TODO_MAIL_PORT` „²“ oder außerhalb 1–65535 und bei Zeilenumbrüchen in den Mail-Einstellungen; Absturz bzw. Hängen bei ungültiger Längenangabe (`Content-Length`) im Webserver; englische Tracebacks bei `todo-web --port 70000` und bei Strg+C in der Löschfrage | Gesamtdurchsicht von Code und Dokumenten (10.12.2026) | fehlende Prüfung von Eingaben aus Umgebung, Netzwerk und Tastatur | PR #75 | u. a. `test_invalid_content_length_gives_400`, `test_invalid_port_gives_german_hint_and_exit_code_2`, `test_delete_aborted_with_ctrl_c_keeps_task`; die Tests zu den Mail-Einstellungen sind durch CR-05 entfallen |
| [#84](https://github.com/zabihsediqi2000-lang/todo-manager/issues/84) | Mail-Adresse ohne „@“ wurde angenommen, der Versand scheiterte dann nur mit „Connection unexpectedly closed“; bei belegtem Port wurde ein neuer Port empfohlen, obwohl meist schon ein `todo-web` lief | Versuch, M-09 durchzuführen, und Bedienung durch den Projektverantwortlichen (11.12.2026) | Adresse wurde nicht geprüft; Meldungen nannten die wahrscheinliche Ursache nicht | Pull Request zu #84 | `test_port_in_use_gives_hint_and_exit_code_1`; die Tests zum Mailversand sind durch CR-05 entfallen |

**Erkenntnis:** Sechs der Fehler (#32, #33, #34, #45, #49, #62) betreffen das Zusammenspiel mit der Umgebung (Browser, Windows-Shell, Windows-Netzwerk) und waren mit Attrappen allein nicht zu finden. #43 und die Funde aus M-08 sind nur zu sehen, wenn ein Mensch auf die Seite schaut, und #62 erst, wenn jemand ohne Vorwissen das Programm benutzt. Die Funde aus #74 zeigen, dass ungewöhnliche Eingaben (Sonderzeichen, Grenzwerte, Abbruch mit Strg+C) gezielt geprüft werden müssen. Das bestätigt, dass neben den Unit-Tests Integrationstests mit echtem Server und manuelle Tests nötig sind.

Offene Issues mit Label `bug`: **keine**.

## 3.5 Nachweis der Qualitätsanforderungen

| NFR | Nachweis | Ergebnis | Status |
|---|---|---|---|
| NFR-01 Antwortzeit ≤ 1 s bei 1.000 Aufgaben | `test_performance.py`: Liste über CLI und Web mit 1.000 Aufgaben in echter Datei | lokal ca. 0,03–0,04 s; besteht auch in der CI unter Windows und Ubuntu | erfüllt |
| NFR-02 kein Datenverlust bei Abbruch | `test_abort_while_saving_keeps_old_file_nfr_02` (Abbruch beim Anlegen der Zwischendatei, beim Schreiben und beim Ersetzen), `test_damaged_data_file_is_reported_and_not_overwritten_nfr_02` | alte Datei unverändert lesbar | erfüllt |
| NFR-03 Erstnutzer in ≤ 2 min | Benutzbarkeitstest mit 3 Personen ([Akzeptanztests 2.3](02-akzeptanztests.md#23-benutzbarkeitstest-nfr-03)); für die CLI zusätzlich `test_help_*_nfr_03` | Durchgang 1 (09.12.2026): Zeiten 0:40, 0:12, 0:20; P3 speicherte eine falsche Frist (Datumsfeld, [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62)); P2 hatte bei P1 zugeschaut. Durchgang 2 (13.12.2026, [#86](https://github.com/zabihsediqi2000-lang/todo-manager/issues/86)) mit drei neuen Personen: 0:10, 0:26, 0:12, alle drei richtig | **erfüllt** für die Weboberfläche (Durchgang 2); Kommandozeile **nicht belegt**: in Durchgang 3 (15.12.2026, [#116](https://github.com/zabihsediqi2000-lang/todo-manager/issues/116)) war nur P1 unabhängig (0:20, richtig, allein mit `--help`); P2 und P3 kannten den Befehl vorher, bei P4 und P5 ist das nicht auszuschließen, P6 gab den Befehl vor dem Aufruf der Hilfe ein ([#119](https://github.com/zabihsediqi2000-lang/todo-manager/issues/119); Mängel im Ablauf siehe [Akzeptanztests 2.3](02-akzeptanztests.md#23-benutzbarkeitstest-nfr-03)); dazu die automatisierten Tests der Hilfe |
| NFR-04 verständliche Fehlermeldungen | Tests zu AK-01.2, 01.5, 04.2, 05.2, 06.2 prüfen den Text der Meldung (betroffene Eingabe und erlaubte Werte bzw. Beispiel); `test_message_names_task_and_problem_in_german_nfr_04` | alle Meldungen nennen Eingabe und Beispiel/erlaubte Werte | erfüllt |
| NFR-05 keine Daten an andere Rechner (Ausnahme aus CR-04 durch CR-05 entfallen) | Integrationstests: Server nur auf `127.0.0.1` (`test_server_listens_only_on_localhost_nfr_05`), fremder `Origin` und `Host` abgelehnt; Code-Review der `import`-Zeilen | keine Bibliothek für Verbindungen zu anderen Rechnern (kein `smtplib`, `urllib.request`, `requests` o. Ä.); Weboberfläche nur `http.server` und `socket` (lokaler Server an `127.0.0.1`, Port exklusiv belegen) sowie `urllib.parse` (Zerlegen von Text) | erfüllt |
| NFR-06 Abdeckung Kernlogik ≥ 80 % | `pytest tests/unit --cov` | 100 % (zur Information: ganzer Code mit Zweigen 99 %, siehe 3.3) | erfüllt |
| NFR-07 Linter ohne Fehler | `ruff check .` | 0 Fehler | erfüllt |
| NFR-08 Windows 11 und Ubuntu 24.04 | Testlauf lokal (Windows) und in GitHub Actions (Windows, Ubuntu) | Windows und Ubuntu 24.04: je 382 bestanden (CI-Lauf des Pull Requests #115) | erfüllt |

## 3.6 Bekannte Einschränkungen

| Einschränkung | Bewertung |
|---|---|
| Laufen Kommandozeile und Browser **gleichzeitig** und speichern im selben Moment, gewinnt der zuletzt gespeicherte Stand. | bewusst in Kauf genommen (A-01, [Architektur 3.4](../architecture/03-komponenten-und-schnittstellen.md)); die Datei wird dabei nie beschädigt (NFR-02). Innerhalb der Weboberfläche tritt es nicht auf, weil der Server die Anfragen nacheinander bearbeitet (Sperre, ADR-006). |
| Die Darstellung im echten Browser (Layout, Dunkelmodus, Farben) ist nicht automatisiert geprüft. | Prüfung durch die manuellen Tests M-01 bis M-08 (bestanden am 09. und 10.12.2026; M-02 bis M-06 und M-08 am 14.12.2026 wiederholt). Fensterbreite und Dunkelmodus wurden dabei im Browser nachgestellt ([Akzeptanztests 2.2](02-akzeptanztests.md#22-manuelle-abnahmetests-im-browser), Fußnote ²) |
| Die Windows-Benachrichtigung (CR-03) kommt nur, solange `todo-web` läuft und die Seite in einem Browser-Tab geöffnet ist. | bewusst so entworfen ([ADR-007](../architecture/adr/ADR-007-javascript-fuer-systembenachrichtigungen.md)); Erinnerungen bei geschlossenem Programm sind Won't ([Priorisierung](../requirements/07-priorisierung.md)); die E-Mail aus CR-04 ist durch CR-05 entfallen |
| Einige Syntaxfehler-Meldungen von `argparse` bleiben englisch; die kurze Hilfe von `todo-web --help` hat englische Überschriften („usage“, „options“). | bekannt aus [ADR-003](../architecture/adr/ADR-003-argparse-fuer-die-kommandozeile.md); Befehle, die Hilfe von `todo` und alle fachlichen Meldungen sind deutsch |

## 3.7 Fazit

Alle 382 automatisierten Tests bestehen. Die Kernlogik ist vollständig abgedeckt, der ganze Code mit Zweigen zu 99 %; die drei übrigen Stellen sind in 3.3 erklärt. Jedes Akzeptanzkriterium ist durch einen Test nachgewiesen (die Kriterien vor CR-03 in beiden Oberflächen). Die Erinnerung per E-Mail ist durch CR-05 entfernt; damit entfällt auch der nie durchgeführte Test M-09. Der Benutzbarkeitstest (NFR-03) hat im ersten Durchgang ein echtes Problem gefunden ([#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62)). Nach der Behebung haben im zweiten Durchgang am 13.12.2026 alle drei neuen Personen die Aufgabe richtig und in höchstens 26 Sekunden angelegt ([#86](https://github.com/zabihsediqi2000-lang/todo-manager/issues/86)); NFR-03 ist damit für die Weboberfläche erfüllt. Für die Kommandozeile ist es nicht belegt: Im dritten Durchgang am 15.12.2026 war nur eine von sechs Personen unabhängig, weil der richtige Befehl während des Tests sichtbar war ([#116](https://github.com/zabihsediqi2000-lang/todo-manager/issues/116)).
