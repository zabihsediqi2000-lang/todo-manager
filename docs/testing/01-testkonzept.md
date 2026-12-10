# 1 Testkonzept

Das Testkonzept legt fest, **was** auf welcher Stufe, **womit** und **woran gemessen** getestet wird. Grundlage sind Kursbuch Kap. 6 (Qualitätssicherung und Testen) und die Projektaufgabe Abschnitt 3.5.

## 1.1 Ziele

| Ziel | Messgröße | Quelle |
|---|---|---|
| Jedes Akzeptanzkriterium ist durch mindestens einen Testfall nachgewiesen | 100 % der AK-xx.y in [Akzeptanztests](02-akzeptanztests.md) mit Ergebnis | User Stories |
| Die Kernlogik ist gründlich getestet | Zeilenabdeckung der Kernlogik ≥ 80 % | NFR-06, QS-1 |
| Der Code hält den Coding-Standard ein | `ruff check .` meldet 0 Fehler | NFR-07 |
| Jede Qualitätsanforderung hat einen Nachweis | NFR-01 bis NFR-08 im [Testbericht](03-testbericht.md) | [NFR-Zuordnung](../architecture/04-nfr-zuordnung.md) |
| Gefundene Fehler sind nachvollziehbar | jeder Fehler als Issue mit Label `bug` und Regressionstest | Projektaufgabe 3.5 |

## 1.2 Teststufen

Die Stufen folgen der Schichtenarchitektur ([ADR-001](../architecture/adr/ADR-001-schichtenarchitektur.md)): Jede Schicht wird zuerst allein und dann im Verbund getestet.

| Stufe | Was wird getestet? | Wie isoliert? | Dateien |
|---|---|---|---|
| **Unit-Test** | einzelne Klassen: `Task`, `TaskCollection`, Aufzählungen; `TaskService`; `JsonTaskRepository`; `SmtpMailer`; `CommandLineInterface`; `WebInterface` | Attrappen statt Datei, Uhr und Mailversand (`InMemoryTaskRepository`, `FixedClock`, `FakeMailer`; für `SmtpMailer` eine nachgebaute SMTP-Klasse, CR-04), [Entwurf 4.4](../design/04-entwurfsprinzipien-und-muster.md#44-test-double-fake)); Eingabe und Ausgabe der CLI als Textpuffer; Web ohne Netzwerk über `WebInterface.handle` | `tests/unit/` |
| **Integrationstest** | Zusammenspiel aller Schichten mit **echter** JSON-Datei in einem temporären Ordner (`tmp_path`); Webserver über echtes HTTP | Umgebungsvariable `TODO_MANAGER_FILE` lenkt die Datei um; Server auf `127.0.0.1` mit freiem Port | `tests/integration/` |
| **Systemtest** | das ausgelieferte Programm als Ganzes: Start mit `python -m todo_manager` als eigener Prozess, Start von `todo-web` (`web_main.main`), Antwortzeit (NFR-01) | wie Integrationstest; Browser-Öffnen und Dauerbetrieb des Servers simuliert | `tests/integration/test_main.py`, `test_web_main.py`, `test_performance.py` |
| **Abnahmetest** | Akzeptanzkriterien AK-01.1 bis AK-16.5 aus Sicht des Nutzers | automatisiert über CLI und Web; zusätzlich manuelle Prüfung im Browser und Benutzbarkeitstest mit 3 Personen (NFR-03) | [02-akzeptanztests.md](02-akzeptanztests.md) |

**Warum auch die Oberflächen testen, obwohl NFR-06 sie nicht misst?** NFR-06 misst bewusst nur die Kernlogik ([ADR-005](../architecture/adr/ADR-005-entwicklungswerkzeuge.md), CR-02). Die Akzeptanzkriterien beschreiben aber, was der Nutzer **sieht**. Deshalb wird jedes AK über die Oberfläche geprüft, und zwar in **beiden** Oberflächen: Für die meisten AKs gibt es einen Test in `test_cli.py` und einen in `test_web.py` mit demselben Kürzel im Namen.

## 1.3 Ableitung der Testfälle

| Technik (Kursbuch Kap. 6) | Anwendung | Beispiele |
|---|---|---|
| **Aus Akzeptanzkriterien** | Jedes AK im Format Gegeben–Wenn–Dann wird ein Testfall: Gegeben = Testdaten, Wenn = Aufruf, Dann = `assert`. Das Kürzel steht im Testnamen. | `test_new_strips_title_ak_01_4`, `test_details_unknown_id_ak_12_3` |
| **Äquivalenzklassen** | gültige und ungültige Eingaben je Feld: Priorität (erlaubt, groß geschrieben, unbekannt), Status, Datum (TT.MM.JJJJ, JJJJ-MM-TT, unmöglich, falsches Format) | `test_parse_due_accepts_iso_and_german_format`, `test_parse_due_rejects_invalid_dates_req_12` |
| **Grenzwerte** | Titel 100/101 Zeichen, Beschreibung 500/501 Zeichen, Frist heute/gestern (überfällig erst **nach** dem Tag, AK-10.3), Schalttag 29.02. | `test_create_task_accepts_title_with_maximum_length_req_02`, `test_list_marks_overdue_ak_10`, `test_new_accepts_leap_day` |
| **Fehlerfälle** | unbekannte ID, beschädigte Datei, Abbruch beim Speichern, fremde Webseite, zu großes Formular, ungültige Längenangabe, fehlende Mail-Einstellungen, abgelehnte Anmeldung am Mailserver | `test_abort_while_saving_keeps_old_file_nfr_02`, `test_post_from_foreign_page_is_rejected_ak_13_4`, `test_rejected_login_gives_hint_without_password_ak_16_4` |
| **Vertragstests** | Dieselben Tests laufen gegen `JsonTaskRepository` **und** die Attrappe `InMemoryTaskRepository`, damit die Attrappe sich wie die echte Datei verhält (LSP, [Entwurf 2](../design/04-entwurfsprinzipien-und-muster.md#2-solid)) | `test_contract_*` in `test_repository.py` |
| **Regressionstests** | Jeder gefundene Fehler bekommt einen Test, der ihn wieder finden würde | siehe [Testbericht 3.4](03-testbericht.md#34-gefundene-fehler) |

**Benennung:** `test_<was>_<erwartung>_<anforderung>`, z. B. `test_delete_with_other_answer_keeps_task_ak_03_2`. So lässt sich zu jedem AK, REQ oder NFR mit einer Suche der Test finden (Traceability).

## 1.4 Werkzeuge und Ablauf

| Werkzeug | Zweck | Befehl |
|---|---|---|
| pytest | Tests ausführen | `pytest` |
| pytest-cov | Abdeckung der Kernlogik messen (Messbereich in `pyproject.toml`) | `pytest --cov` |
| ruff | Coding-Standard (Linter und Formatierung) | `ruff check .`, `ruff format --check src tests` |
| GitHub Actions | alle drei Prüfungen bei jedem Push und Pull Request unter Windows und Ubuntu (NFR-08) | `.github/workflows/ci.yml` (#28) |

**Ablauf je Änderung:** Tests lokal grün → Pull Request → CI grün → Merge. Ein Fehler, der beim Testen auffällt, wird als Issue mit Label `bug` angelegt, mit Regressionstest behoben und im Testbericht aufgeführt.

**Testdaten:** Tests legen ihre Daten selbst an (`Task(...)`-Objekte oder Aufrufe von `neu`). Das Datum ist fest (meist `FixedClock(10.12.2026)`), damit „überfällig“, „heute fällig“ und „bald fällig“ immer gleich ausfallen (AK-10.x, AK-14.x). Die echte Datendatei des Nutzers wird nie berührt, und kein Test sendet eine echte E-Mail (`FakeMailer`, nachgebaute SMTP-Klasse).

## 1.5 Endekriterien

Eine Version (v0.9, v1.0) gilt als getestet, wenn

1. alle automatisierten Tests unter Windows und Ubuntu bestehen,
2. die Abdeckung der Kernlogik ≥ 80 % ist,
3. `ruff check .` 0 Fehler meldet,
4. jedes AK im [Akzeptanztest-Dokument](02-akzeptanztests.md) das Ergebnis „bestanden“ hat,
5. keine offenen Issues mit Label `bug` existieren.
