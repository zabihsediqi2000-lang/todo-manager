# 3 Testbericht

Ergebnis der Tests nach dem [Testkonzept](01-testkonzept.md). Der Bericht wird bei jedem Meilenstein fortgeschrieben.

## 3.1 Testumgebung

| Merkmal | Wert |
|---|---|
| Datum | 08.12.2026 |
| Stand | Branch `docs/31-testdokumentation` (Basis: `main` nach Merge von PR #27) |
| Betriebssystem | Windows 11 Home (lokal) |
| Python | 3.12.10 |
| Werkzeuge | pytest 9.2.0, pytest-cov, ruff 0.17.6 |
| Ubuntu 24.04 | über GitHub Actions ([#28](https://github.com/zabihsediqi2000-lang/todo-manager/issues/28)); Ergebnis wird nach dem Merge von #28 nachgetragen |

## 3.2 Ergebnis der automatisierten Tests

```text
pytest
305 passed in 4.87s
```

| Datei | Stufe | Tests (mit Parametrisierung) | Ergebnis |
|---|---|---|---|
| `tests/unit/test_model.py` | Unit | 51 | bestanden |
| `tests/unit/test_service.py` | Unit | 55 | bestanden |
| `tests/unit/test_repository.py` | Unit (inkl. Vertragstests mit echter Datei) | 52 | bestanden |
| `tests/unit/test_cli.py` | Unit (Präsentation) | 70 | bestanden |
| `tests/unit/test_web.py` | Unit (Präsentation) | 60 | bestanden |
| `tests/integration/test_main.py` | Integration / System (Kommandozeile, eigener Prozess) | 5 | bestanden |
| `tests/integration/test_web_server.py` | Integration / System (echter Server, HTTP) | 9 | bestanden |
| `tests/integration/test_web_main.py` | System (Start von `todo-web`) | 3 | bestanden |
| **Summe** | | **305** | **0 fehlgeschlagen** |

Der Performancetest `tests/integration/test_performance.py` (NFR-01) liegt im Branch von #28 und ist hier noch nicht enthalten (siehe 3.5).

**Akzeptanztests:** 38 von 38 Testfällen bestanden ([Akzeptanztests 2.1](02-akzeptanztests.md#21-automatisierte-akzeptanztests)). Die manuellen Tests im Browser (M-01 bis M-06) und der Benutzbarkeitstest (NFR-03) sind noch durchzuführen.

## 3.3 Testabdeckung

**Kernlogik (NFR-06, Messbereich laut `pyproject.toml`):** nur mit den Unit-Tests gemessen (`pytest tests/unit --cov`):

| Modul | Anweisungen | nicht ausgeführt | Abdeckung |
|---|---|---|---|
| `model.py` | 114 | 0 | 100 % |
| `service.py` | 67 | 0 | 100 % |
| `repository.py` | 107 | 0 | 100 % |
| `clock.py` | 4 | 0 | 100 % |
| **Kernlogik** | **292** | **0** | **100 %** (gefordert ≥ 80 %) |

**Gesamter Code zur Information** (alle Tests, ohne Ausschlüsse): 751 Anweisungen, 3 nicht ausgeführt, **99 %**. Nicht ausgeführt werden nur die zwei Zeilen `sys.exit(main())` unter `if __name__ == "__main__":` (werden beim Start als Programm ausgeführt, im Test wird `main()` direkt aufgerufen) und in `web.py` der Abbruch beim Wegwerfen eines Formulars, wenn der Browser weniger schickt als angekündigt.

**Coding-Standard (NFR-07):** `ruff check .` → `All checks passed!`; `ruff format --check src tests` → keine Abweichung.

## 3.4 Gefundene Fehler

Alle Fehler wurden während der Entwicklung gefunden, **vor** der Übernahme in `main` behoben (Ausnahme: #36, gefunden im Code-Review nach dem Merge) und durch einen Regressionstest abgesichert. Jeder Fehler ist als Issue mit Label `bug` dokumentiert.

| Issue | Fehler | Gefunden durch | Ursache | Behoben in | Regressionstest |
|---|---|---|---|---|---|
| [#32](https://github.com/zabihsediqi2000-lang/todo-manager/issues/32) | Weboberfläche lehnte die **eigenen** Formulare mit 403 ab | manueller Test im Browser | `Referrer-Policy: no-referrer` → Browser sendet `Origin: null` | PR #27 | `test_pages_are_utf8_with_security_headers`, `test_post_from_own_page_is_accepted` |
| [#33](https://github.com/zabihsediqi2000-lang/todo-manager/issues/33) | `"j" \| todo loeschen 1` brach trotz „j“ ab | manueller Test in PowerShell | PowerShell stellt ein Byte-Order-Mark voran | PR #25 | `test_delete_ignores_whitespace_and_bom_around_j` |
| [#34](https://github.com/zabihsediqi2000-lang/todo-manager/issues/34) | Fehlerseite 413/403 kam unter Windows nicht an | Integrationstest mit echtem Server (sporadisch) | Antwort ohne den Inhalt der Anfrage zu lesen | PR #27 | `test_too_large_form_is_rejected`, `test_post_from_foreign_page_is_rejected_ak_13_4` |
| [#35](https://github.com/zabihsediqi2000-lang/todo-manager/issues/35) | Kurzhilfe bei Syntaxfehler auf stdout statt stderr | Unit-Test | `print_usage()` schreibt standardmäßig nach stdout | PR #25 | `test_syntax_errors_return_exit_code_2_and_write_to_err` |
| [#36](https://github.com/zabihsediqi2000-lang/todo-manager/issues/36) | Datei mit `"version": true` wurde als Version 1 geladen | Code-Review | `bool` ist in Python eine Unterklasse von `int` | PR #21 | `test_repository.py`, Fälle „Version ist bool“, „next_id ist bool“ |

**Erkenntnis:** Drei der fünf Fehler (#32, #33, #34) betreffen das Zusammenspiel mit der Umgebung (Browser, Windows-Shell, Windows-Netzwerk) und waren mit Attrappen allein nicht zu finden. Das bestätigt, dass neben den Unit-Tests Integrationstests mit echtem Server und manuelle Tests nötig sind.

Offene Issues mit Label `bug`: **keine**.

## 3.5 Nachweis der Qualitätsanforderungen

| NFR | Nachweis | Ergebnis | Status |
|---|---|---|---|
| NFR-01 Antwortzeit ≤ 1 s bei 1.000 Aufgaben | `test_performance.py`: Liste über CLI und Web mit 1.000 Aufgaben in echter Datei | lokal ca. 0,03–0,04 s | erfüllt (Test im Branch von #28, Merge ausstehend) |
| NFR-02 kein Datenverlust bei Abbruch | `test_abort_while_saving_keeps_old_file_nfr_02`, `test_damaged_data_file_is_reported_and_not_overwritten_nfr_02` | alte Datei unverändert lesbar | erfüllt |
| NFR-03 Erstnutzer in ≤ 2 min | Benutzbarkeitstest mit 3 Personen ([Akzeptanztests 2.3](02-akzeptanztests.md#23-benutzbarkeitstest-nfr-03)); für die CLI zusätzlich `test_help_*_nfr_03` | – | **offen** (Durchführung durch den Entwickler) |
| NFR-04 verständliche Fehlermeldungen | Tests zu AK-01.2, 01.5, 04.2, 05.2, 06.2 prüfen den Text der Meldung (betroffene Eingabe und erlaubte Werte bzw. Beispiel); `test_message_names_task_and_problem_in_german_nfr_04` | alle Meldungen nennen Eingabe und Beispiel/erlaubte Werte | erfüllt |
| NFR-05 keine Daten an andere Rechner | Integrationstests: Server nur auf `127.0.0.1` (`test_server_listens_only_on_localhost_nfr_05`), fremder `Origin` und `Host` abgelehnt; Code-Review der `import`-Zeilen | nur `http.server` (lokaler Server) und `urllib.parse` (nur Zerlegen von Text) in `web.py`/`web_views.py`; keine Bibliothek, die Verbindungen aufbaut | erfüllt |
| NFR-06 Abdeckung Kernlogik ≥ 80 % | `pytest tests/unit --cov` | 100 % | erfüllt |
| NFR-07 Linter ohne Fehler | `ruff check .` | 0 Fehler | erfüllt |
| NFR-08 Windows 11 und Ubuntu 24.04 | Testlauf lokal (Windows) und in GitHub Actions (Windows, Ubuntu) | Windows: 305 bestanden | **teilweise** (Ubuntu nach Merge von #28) |

## 3.6 Bekannte Einschränkungen

| Einschränkung | Bewertung |
|---|---|
| Laufen Kommandozeile und Browser **gleichzeitig** und speichern im selben Moment, gewinnt der zuletzt gespeicherte Stand. | bewusst in Kauf genommen (A-01, [Architektur 3.4](../architecture/03-komponenten-und-schnittstellen.md)); die Datei wird dabei nie beschädigt (NFR-02). Innerhalb der Weboberfläche tritt es nicht auf, weil der Server eine Anfrage nach der anderen bearbeitet. |
| Die Darstellung im echten Browser (Layout, Dunkelmodus) ist nicht automatisiert geprüft. | Prüfung durch die manuellen Tests M-01 bis M-06 |
| Einige Syntaxfehler-Meldungen von `argparse` bleiben englisch. | bekannt aus [ADR-003](../architecture/adr/ADR-003-argparse-fuer-die-kommandozeile.md); Befehle, Hilfe und alle fachlichen Meldungen sind deutsch |

## 3.7 Fazit

Alle automatisierten Tests bestehen, die Kernlogik ist vollständig abgedeckt, und jedes Akzeptanzkriterium ist in beiden Oberflächen nachgewiesen. Für die Abnahme von v0.9 fehlen noch: Benutzbarkeitstest (NFR-03), manuelle Browsertests M-01 bis M-06 und der Testlauf unter Ubuntu (NFR-08, nach Merge von #28).
