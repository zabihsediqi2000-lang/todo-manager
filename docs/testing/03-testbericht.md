# 3 Testbericht

Ergebnis der Tests nach dem [Testkonzept](01-testkonzept.md). Der Bericht wird bei jedem Meilenstein fortgeschrieben.

## 3.1 Testumgebung

| Merkmal | Wert |
|---|---|
| Datum | 09.12.2026 |
| Stand | Branch `fix/datumsfeld-tt-mm-jjjj` mit der Behebung von [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62) (vor dem Merge) |
| Betriebssystem | Windows 11 Home (lokal); in GitHub Actions `windows-latest` und Ubuntu 24.04.5 LTS |
| Python | 3.12.10 |
| Werkzeuge | pytest 9.2.0, pytest-cov, ruff 0.17.6 |
| CI | GitHub Actions, `.github/workflows/ci.yml` (#28, PR #40); läuft bei jedem Push und Pull Request |

## 3.2 Ergebnis der automatisierten Tests

| Umgebung | Ergebnis |
|---|---|
| Windows 11, lokal | 313 passed in 8.39s |
| GitHub Actions, Ubuntu 24.04 | 313 passed (CI-Lauf des Pull Requests zu #62); `ruff check` und `ruff format --check` ohne Befund; Abdeckung Kernlogik 100 % |
| GitHub Actions, Windows | 313 passed (CI-Lauf des Pull Requests zu #62); `ruff check` und `ruff format --check` ohne Befund; Abdeckung Kernlogik 100 % |

| Datei | Stufe | Tests (mit Parametrisierung) | Ergebnis |
|---|---|---|---|
| `tests/unit/test_model.py` | Unit | 51 | bestanden |
| `tests/unit/test_service.py` | Unit | 55 | bestanden |
| `tests/unit/test_repository.py` | Unit (inkl. Vertragstests mit echter Datei) | 52 | bestanden |
| `tests/unit/test_cli.py` | Unit (Präsentation) | 70 | bestanden |
| `tests/unit/test_web.py` | Unit (Präsentation) | 63 | bestanden |
| `tests/integration/test_main.py` | Integration / System (Kommandozeile, eigener Prozess) | 5 | bestanden |
| `tests/integration/test_web_server.py` | Integration / System (echter Server, HTTP) | 10 | bestanden |
| `tests/integration/test_web_main.py` | System (Start von `todo-web`) | 4 | bestanden |
| `tests/integration/test_performance.py` | System (Antwortzeit, NFR-01) | 3 | bestanden |
| **Summe** | | **313** | **0 fehlgeschlagen** |

**Akzeptanztests:** 38 von 38 Testfällen bestanden ([Akzeptanztests 2.1](02-akzeptanztests.md#21-automatisierte-akzeptanztests)). Die manuellen Tests im Browser M-01 bis M-06 sind am 09.12.2026 bestanden ([Akzeptanztests 2.2](02-akzeptanztests.md#22-manuelle-abnahmetests-im-browser)); dabei wurden die Fehler #43 und #45 gefunden, bei der Vorbereitung des Benutzbarkeitstests außerdem #49; alle drei sind behoben. Der Benutzbarkeitstest (NFR-03) wurde am 09.12.2026 durchgeführt und hat das Problem [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62) gefunden (siehe 3.5).

## 3.3 Testabdeckung

**Kernlogik (NFR-06, Messbereich laut `pyproject.toml`):** nur mit den Unit-Tests gemessen (`pytest tests/unit --cov`):

| Modul | Anweisungen | nicht ausgeführt | Abdeckung |
|---|---|---|---|
| `model.py` | 114 | 0 | 100 % |
| `service.py` | 67 | 0 | 100 % |
| `repository.py` | 107 | 0 | 100 % |
| `clock.py` | 4 | 0 | 100 % |
| **Kernlogik** | **292** | **0** | **100 %** (gefordert ≥ 80 %) |

**Gesamter Code zur Information** (alle Tests, ohne Ausschlüsse): 766 Anweisungen, 3 nicht ausgeführt, **99 %**. Nicht ausgeführt werden nur die zwei Zeilen `sys.exit(main())` unter `if __name__ == "__main__":` (werden beim Start als Programm ausgeführt, im Test wird `main()` direkt aufgerufen) und in `web.py` der Abbruch beim Wegwerfen eines Formulars, wenn der Browser weniger schickt als angekündigt.

**Coding-Standard (NFR-07):** `ruff check .` → `All checks passed!`; `ruff format --check src tests` → keine Abweichung.

## 3.4 Gefundene Fehler

Alle Fehler wurden während der Entwicklung gefunden, **vor** der Übernahme in `main` behoben (Ausnahmen: #36, gefunden im Code-Review, sowie #43, #45, #49 und #62, gefunden bei manuellen Tests und im Benutzbarkeitstest, jeweils nach dem Merge) und durch einen Regressionstest abgesichert. Jeder Fehler ist als Issue mit Label `bug` dokumentiert.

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
| [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62) | Frist „15.01.2027“ wurde als 01.12.2027 gespeichert | Benutzbarkeitstest NFR-03, Person 3 (09.12.2026) | Datumsfeld `type=date` richtet sein Format nach der Sprache des Browsers (Englisch: `mm/dd/yyyy`); ein vertauschtes Datum ist oft trotzdem gültig und fällt nicht auf | Pull Request zu #62 | `test_due_field_asks_for_german_format_not_browser_date_field`, `test_due_typed_as_day_month_year_is_stored_correctly` |

**Erkenntnis:** Sechs der neun Fehler (#32, #33, #34, #45, #49, #62) betreffen das Zusammenspiel mit der Umgebung (Browser, Windows-Shell, Windows-Netzwerk) und waren mit Attrappen allein nicht zu finden. #43 ist nur zu sehen, wenn ein Mensch auf die Seite schaut, und #62 erst, wenn jemand ohne Vorwissen das Programm benutzt. Das bestätigt, dass neben den Unit-Tests Integrationstests mit echtem Server und manuelle Tests nötig sind.

Offene Issues mit Label `bug`: **keine**.

## 3.5 Nachweis der Qualitätsanforderungen

| NFR | Nachweis | Ergebnis | Status |
|---|---|---|---|
| NFR-01 Antwortzeit ≤ 1 s bei 1.000 Aufgaben | `test_performance.py`: Liste über CLI und Web mit 1.000 Aufgaben in echter Datei | lokal ca. 0,03–0,04 s; besteht auch in der CI unter Windows und Ubuntu | erfüllt |
| NFR-02 kein Datenverlust bei Abbruch | `test_abort_while_saving_keeps_old_file_nfr_02`, `test_damaged_data_file_is_reported_and_not_overwritten_nfr_02` | alte Datei unverändert lesbar | erfüllt |
| NFR-03 Erstnutzer in ≤ 2 min | Benutzbarkeitstest mit 3 Personen ([Akzeptanztests 2.3](02-akzeptanztests.md#23-benutzbarkeitstest-nfr-03)); für die CLI zusätzlich `test_help_*_nfr_03` | Durchgang 1 (09.12.2026): Zeiten 0:40, 0:12, 0:20; P3 speicherte eine falsche Frist (Datumsfeld, [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62)); P2 hatte bei P1 zugeschaut | **nicht erfüllt** in Durchgang 1; Ursache behoben, Durchgang 2 mit neuen Personen offen |
| NFR-04 verständliche Fehlermeldungen | Tests zu AK-01.2, 01.5, 04.2, 05.2, 06.2 prüfen den Text der Meldung (betroffene Eingabe und erlaubte Werte bzw. Beispiel); `test_message_names_task_and_problem_in_german_nfr_04` | alle Meldungen nennen Eingabe und Beispiel/erlaubte Werte | erfüllt |
| NFR-05 keine Daten an andere Rechner | Integrationstests: Server nur auf `127.0.0.1` (`test_server_listens_only_on_localhost_nfr_05`), fremder `Origin` und `Host` abgelehnt; Code-Review der `import`-Zeilen | nur `http.server` (lokaler Server) und `urllib.parse` (nur Zerlegen von Text) in `web.py`/`web_views.py`; keine Bibliothek, die Verbindungen aufbaut | erfüllt |
| NFR-06 Abdeckung Kernlogik ≥ 80 % | `pytest tests/unit --cov` | 100 % | erfüllt |
| NFR-07 Linter ohne Fehler | `ruff check .` | 0 Fehler | erfüllt |
| NFR-08 Windows 11 und Ubuntu 24.04 | Testlauf lokal (Windows) und in GitHub Actions (Windows, Ubuntu) | Windows und Ubuntu 24.04: je 311 bestanden (CI-Lauf nach PR #50) | erfüllt |

## 3.6 Bekannte Einschränkungen

| Einschränkung | Bewertung |
|---|---|
| Laufen Kommandozeile und Browser **gleichzeitig** und speichern im selben Moment, gewinnt der zuletzt gespeicherte Stand. | bewusst in Kauf genommen (A-01, [Architektur 3.4](../architecture/03-komponenten-und-schnittstellen.md)); die Datei wird dabei nie beschädigt (NFR-02). Innerhalb der Weboberfläche tritt es nicht auf, weil der Server die Anfragen nacheinander bearbeitet (Sperre, ADR-006). |
| Die Darstellung im echten Browser (Layout, Dunkelmodus) ist nicht automatisiert geprüft. | Prüfung durch die manuellen Tests M-01 bis M-06 (bestanden am 09.12.2026) |
| Einige Syntaxfehler-Meldungen von `argparse` bleiben englisch. | bekannt aus [ADR-003](../architecture/adr/ADR-003-argparse-fuer-die-kommandozeile.md); Befehle, Hilfe und alle fachlichen Meldungen sind deutsch |

## 3.7 Fazit

Alle automatisierten Tests bestehen, die Kernlogik ist vollständig abgedeckt, und jedes Akzeptanzkriterium ist in beiden Oberflächen nachgewiesen. Der Benutzbarkeitstest (NFR-03) hat im ersten Durchgang ein echtes Problem gefunden ([#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62)), das inzwischen behoben ist. Für die Abnahme von v0.9 fehlt der zweite Durchgang mit neuen Personen.
