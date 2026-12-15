# Traceability-Matrix

Die Matrix verfolgt jede Anforderung **vorwärts** bis zu Code und Test und jedes Modul **rückwärts** bis zur Anforderung (Kursbuch Kap. 2: Nachverfolgbarkeit). So ist zu jeder Zeile im Code klar, warum es sie gibt, und zu jeder Anforderung, wo und wie sie umgesetzt und geprüft ist.

**Kette:** Ziel → Epic → User Story → Akzeptanzkriterium → Anforderung (REQ/NFR) → Use Case → Architektur (Komponente, ADR) → Entwurf (Klasse, Sequenz) → Code → Test.

| Abkürzung | Dokument |
|---|---|
| Z, EP, US, AK | [Vision](requirements/01-vision-und-ziele.md), [Epics und User Stories](requirements/03-epics-und-user-stories.md) |
| UC | [Use Cases](requirements/04-use-cases.md) |
| REQ / NFR, RB | [Funktionale](requirements/05-funktionale-anforderungen.md) / [nichtfunktionale Anforderungen](requirements/06-nichtfunktionale-anforderungen.md) |
| ADR | [Architekturentscheidungen](architecture/adr/) |
| KD 1.x, SD 2.x | [Klassendiagramm](design/01-klassendiagramm.md), [Sequenzdiagramme](design/02-sequenzdiagramme.md) |
| TC-xx | Testfall in [Akzeptanztests](testing/02-akzeptanztests.md) (je ein Test für CLI und Web) |

**Stand:** 15.12.2026, nach #114 und #116: Die Zeile NFR-06 nennt zusätzlich die Abdeckung des ganzen Codes mit Zweigen, die Zeile NFR-03 den Benutzbarkeitstest der Kommandozeile. Davor 14.12.2026, nach CR-05 (#110): Die Erinnerung per E-Mail ist entfernt; US-16, REQ-27 und REQ-28 sind als gestrichen markiert, die Zeile für `mail.py` ist entfernt. Davor (v1.0): nach CR-03, CR-04, der Gesamtdurchsicht #74 und den Hinweisen aus #84; danach nur Kommentare im Code ergänzt (#93, #95, #97) und in der Abschlussdurchsicht Dokumente überarbeitet (#102 bis #104: AK-13.4 als Gegeben–Wenn–Dann formuliert, Use-Case- und Aktivitätsdiagramm neu gezeichnet). Regressionstests zu Fehlern stehen in der Zeile der betroffenen Anforderung.

## 1 Ziele und Epics

| Ziel | Epic | User Stories |
|---|---|---|
| Z-1 Aufgaben schnell erfassen | EP-01 Aufgaben erfassen und pflegen | US-01, US-02, US-03 |
| Z-2 Wichtiges zuerst erkennen, Z-3 Fristen einhalten | EP-02 Aufgaben organisieren | US-04, US-05, US-06 |
| Z-0 Eigene Aufgaben zuverlässig im Blick behalten (dazu Z-2, Z-3) | EP-03 Überblick behalten | US-07, US-08, US-09, US-10, US-12, US-14, US-15 (CR-03); US-16 (CR-04) durch CR-05 gestrichen |
| Z-4 Keine Aufgaben verlieren | EP-04 Daten sichern | US-11 |
| Z-0 (CR-02) | EP-05 Im Browser bedienen | US-13 |

## 2 Funktionale Anforderungen: vorwärts bis zum Test

Code: `model` = `model.py`, `service` = `service.py` (`TaskService`), `repo` = `repository.py`, `cli` = `cli.py` (`CommandLineInterface`), `web` = `web.py` (`WebInterface`), `views` = `web_views.py`. Tests ohne Dateiangabe stehen in `test_service.py` bzw. `test_model.py`.

| REQ | US / AK | UC | Architektur | Entwurf | Code | Unit-Test der Logik | Akzeptanztest |
|---|---|---|---|---|---|---|---|
| REQ-01 Anlegen mit Titel | US-01 / AK-01.1 | UC-01 | TaskService, CLI, Web | KD 1.3, SD 2.1, SD 2.6 | `service.create_task`; `cli._cmd_new`; `web._create` | `test_create_task_stores_all_given_fields_req_01` | TC-01 |
| REQ-02 Titel getrimmt, 1–100 Zeichen | US-01, US-02 / AK-01.2, AK-01.4 | UC-01, UC-02 | Domain | KD 1.3 (Invarianten von `Task`) | `model.Task.__post_init__`; Trimmen in `service.create_task`/`update_task` | `test_create_task_strips_title_req_02`, `test_create_task_rejects_invalid_title_and_saves_nothing_req_02`, `test_create_task_accepts_title_with_maximum_length_req_02` | TC-02, TC-04 |
| REQ-03 neue ID = größte + 1, nie wiederverwendet | US-01 / AK-01.6 | UC-01 | Domain | KD 1.3 (`TaskCollection`) | `model.TaskCollection.issue_id` | `test_create_task_issues_increasing_ids_req_03`, `test_create_task_never_reuses_id_of_deleted_task_req_03` | TC-06 |
| REQ-04 ID nach Anlegen anzeigen | US-01 / AK-01.1 | UC-01 | CLI, Web | SD 2.1, SD 2.6 | `cli._cmd_new`; `web._success_message` | – (Ausgabe) | TC-01; `test_web.py::test_create_shows_success_message_req_04` |
| REQ-05 Standard „mittel“, Status „offen“ | US-01 / AK-01.1 | UC-01 | TaskService | KD 1.3 | `service.create_task` | `test_create_task_uses_defaults_req_05` | TC-01 |
| REQ-06 Beschreibung ≤ 500 Zeichen | US-01, US-02 / AK-01.5 | UC-01, UC-02 | Domain | KD 1.3 | `model.Task.__post_init__`, `MAX_DESCRIPTION_LENGTH` | `test_create_task_rejects_too_long_description_and_saves_nothing_req_06` | TC-05 |
| REQ-07 Felder ändern, Rest bleibt | US-02 / AK-02.1 | UC-02 | TaskService | KD 1.3 | `service.update_task`; `cli._cmd_edit`; `web._edit` | `test_update_task_changes_only_given_field_req_07` | TC-07 |
| REQ-08 unbekannte ID → Meldung, nichts ändern | US-02, 03, 06, 12 / AK-02.2, AK-12.3 | UC-06 | Domain, Fehlerkonzept (Architektur 3.2) | KD 1.2, SD 2.3 | `model.TaskCollection.get/replace/remove` → `TaskNotFoundError`; `cli.run`; `web.handle` (404) | `test_update_task_with_unknown_id_changes_nothing_req_08`, `test_delete_task_with_unknown_id_changes_nothing_req_08` | TC-08, TC-32 |
| REQ-09 Löschen nach Bestätigung | US-03 / AK-03.1, AK-03.2, AK-13.3 | UC-03 | CLI, Web (Dialog in der Präsentation) | SD 2.3, KD 1.3 (Seiten) | `service.delete_task`; `cli._cmd_delete`; `web._confirm_delete`, `web._delete`, `views.delete_page` | `test_delete_task_removes_task_and_saves_req_09_req_19` | TC-09, TC-10, TC-37 |
| REQ-10 Priorität hoch/mittel/niedrig | US-04 / AK-04.1–04.3 | UC-01, UC-02 | Domain | KD 1.3 (`Priority`) | `model.Priority.from_text` | `test_model.py::test_priority_from_text_ignores_case_ak_04_3`, `test_priority_from_text_rejects_unknown_value_and_names_allowed_ak_04_2` | TC-11, TC-12, TC-13 |
| REQ-11 Frist setzen, ändern, entfernen | US-05 / AK-05.1, AK-05.3 | UC-01, UC-02 | CLI, Web, TaskService | KD 1.3 (`clear_due`) | `model.parse_date` (CLI und Web); `web.parse_due`; `service.update_task(clear_due=…)` | `test_update_task_changes_only_given_field_req_07` | TC-14, TC-16; Regression [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62): `test_web.py::test_due_field_asks_for_german_format_not_browser_date_field`, `test_due_typed_as_day_month_year_is_stored_correctly` |
| REQ-12 ungültiges Datum mit Beispiel ablehnen | US-05 / AK-05.2 | UC-01, UC-02 | CLI, Web | KD 1.2 | `model.parse_date` (CLI und Web); `web.parse_due` | `test_model.py::test_parse_date_rejects_other_input_with_example_req_12`, `test_web.py::test_parse_due_rejects_invalid_dates_req_12` | TC-15 |
| REQ-13 Status setzen, jeder Wechsel erlaubt | US-06 / AK-06.1–06.3 | UC-04 | Domain, TaskService | KD 1.3, SD 2.5 (Zustandsdiagramm) | `model.Status.from_text`; `service.change_status`; `cli._cmd_status`; `web._change_status` | `test_change_status_allows_every_transition_req_13` | TC-17, TC-18, TC-19 |
| REQ-14 Tabelle, nach ID | US-07 / AK-07.1 | UC-05 | TaskService, CLI, Web | SD 2.2 | `service.list_tasks`; `cli._format_table`; `views.list_page` | `test_list_tasks_without_options_sorts_by_id_req_14` | TC-20 |
| REQ-15 „Keine Aufgaben vorhanden.“ | US-07 / AK-07.2, AK-11.2 | UC-05 | CLI, Web | SD 2.2 | `cli._cmd_list`; `views.list_page` | `test_list_tasks_without_tasks_is_empty_req_15` | TC-21, TC-34 |
| REQ-16 Filter Status/Priorität (UND) | US-08 / AK-08.1, AK-08.2 | UC-07 | TaskService | SD 2.2 | `service.list_tasks` | `test_list_tasks_combines_filters_with_and_req_16` | TC-22, TC-23 |
| REQ-17 Sortieren nach Frist/Priorität | US-09 / AK-09.1–09.3 | UC-08 | TaskService | KD 1.3 (Sortiertabelle), Entwurf 4.3 (Strategy) | `service._SORT_KEYS` | `test_list_tasks_sorts_by_due_without_due_last_then_id_req_17`, `test_list_tasks_filters_first_then_sorts_req_17` | TC-24, TC-25, TC-26 |
| REQ-18 „ÜBERFÄLLIG“ | US-10 / AK-10.1–10.3 | UC-05 | Domain, SystemClock | SD 2.2 | `model.Task.is_overdue`; `clock.SystemClock` | `test_list_tasks_marks_overdue_tasks_req_18`, `test_list_tasks_due_today_is_not_overdue_req_18` | TC-27, TC-28, TC-29 |
| REQ-19 jede Änderung sofort speichern | US-11 / AK-11.1 | UC-01–UC-04 | JsonTaskRepository, ADR-002 | SD 2.4 | `repo.JsonTaskRepository.save` (aus jeder ändernden Operation von `service`) | `test_create_task_saves_immediately_req_19`; `test_repository.py::test_contract_saved_tasks_are_loaded_again_req_19` | TC-33 |
| REQ-20 beim Start laden, leer ohne Datei | US-11 / AK-11.2 | UC-01–UC-05, UC-09 | JsonTaskRepository | SD 2.2, Datenmodell | `repo.JsonTaskRepository.load`, `repo.default_data_path` | `test_repository.py::test_contract_load_without_data_returns_empty_collection_req_20` | TC-34 |
| REQ-21 Detailanzeige | US-12 / AK-12.1–12.3 | UC-09 | TaskService, CLI, Web | KD 1.3 | `service.get_task_info`; `cli._cmd_show`, `cli._format_details`; `views.detail_page` | `test_get_task_info_marks_overdue_task_req_21` | TC-30, TC-31, TC-32 |
| REQ-22 alles im Browser, gleicher Speicher | US-13 / AK-13.1–13.4 | UC-01–UC-09 | Web, ADR-006 | KD 1.3 (Web), SD 2.6 | `web.py`, `web_views.py`, `web_main.py`, `static/style.css`; gemeinsame Datei über `repo.default_data_path` | – (Präsentation) | TC-35 bis TC-38; Regressionen: #43 `test_web.py::test_done_task_strikes_through_only_title_not_buttons`, #45 `test_web_main.py::test_second_todo_web_on_same_port_is_rejected`, #49 `test_web_server.py::test_open_idle_connection_does_not_block_other_requests` |
| REQ-23 rot/gelb/Haken, Frist als Text | US-14 / AK-14.1–14.5 | UC-05 | Domain, Web | KD 1.3 (`Urgency`, `Task.urgency`) | `model.Task.urgency`, `model.Task.days_until_due`, `model.TaskInfo.of`; `views._list_row`, `views._due_html`, `views.relative_due`, `views._check_mark`; `style.css` | `test_model.py::test_urgency_follows_glossary`, `test_done_task_is_never_urgent_ak_14_5`, `test_days_until_due`; `test_list_tasks_adds_urgency_and_days_req_23` | TC-39 bis TC-43, M-08 |
| REQ-24 Kennzahlen und Fortschritt, ohne Filter | US-14 / AK-14.6 | UC-05 | TaskService, Web | KD 1.3 (`TaskOverview`) | `service.get_overview`; `views._overview_html` | `test_overview_counts_all_tasks_ak_14_6`, `test_overview_of_empty_list` | TC-44 |
| REQ-25 Erinnerungshinweis in Web und CLI | US-15 / AK-15.1–15.3 | UC-05, UC-10 | TaskService, Web, CLI | KD 1.3 | `service.get_overview`; `views._reminder_html`, `views.reminder_text`; `cli._cmd_list` | `test_overview_lists_due_tasks_oldest_first_ak_15_1`, `test_overview_without_due_tasks_ak_15_2` | TC-45 bis TC-47 |
| REQ-26 Systembenachrichtigung | US-15 / AK-15.4, AK-15.5 | UC-10 | Web, ADR-007 | KD 1.3 (Route `/erinnerungen`) | `web._reminders`, `web._static_file`; `static/erinnerung.js` | – (Präsentation; JSON: `test_web.py::test_reminder_json_for_notifications_req_26`) | TC-48, TC-49, M-07 |
| REQ-27 *(gestrichen durch CR-05; bisher Befehl `erinnern` mit `--mail`)* | US-16 *(gestrichen)* | – | – | – | – | – | TC-50, TC-51, TC-54 entfallen |
| REQ-28 *(gestrichen durch CR-05; bisher Fehler, Verschlüsselung und Passwortschutz beim Mailversand)* | US-16 *(gestrichen)* | – | – | – | – | – | TC-52, TC-53 entfallen |

**Vollständigkeit:** Jede der 26 gültigen funktionalen Anforderungen (REQ-27 und REQ-28 sind gestrichen) hat Code und mindestens einen Test. Jede Anforderung außer REQ-04, REQ-22 und REQ-26 (reine Präsentation) hat zusätzlich einen Unit-Test der Logik. Für REQ-26 ist nur der Server-Teil automatisch getestet; das Skript im Browser prüft der manuelle Test M-07.

## 3 Qualitätsanforderungen und Randbedingungen

| NFR / RB | Szenario | Entscheidung | Umsetzung im Code | Nachweis |
|---|---|---|---|---|
| NFR-01 1.000 Aufgaben ≤ 1 s | – | ADR-002 | alles im Speicher filtern und sortieren (`service.list_tasks`) | `tests/integration/test_performance.py` (#28) |
| NFR-02 kein Datenverlust | QS-2 | ADR-002 | `repo.JsonTaskRepository.save`: temporäre Datei, `os.fsync`, `os.replace` | `test_abort_while_saving_keeps_old_file_nfr_02`, `test_damaged_data_file_is_reported_and_not_overwritten_nfr_02` |
| NFR-03 Erstnutzer ≤ 2 min | – | ADR-006, ADR-003 | beschriftete Formulare (`web_views`); deutsche Hilfe (`cli._Parser`) | Benutzbarkeitstest ([Akzeptanztests 2.3](testing/02-akzeptanztests.md#23-benutzbarkeitstest-nfr-03)): Durchgang 1 am 09.12.2026 nicht erfüllt, Ursache #62 behoben; Durchgang 2 am 13.12.2026 erfüllt (#86); Durchgang 3 Kommandozeile am 15.12.2026 nicht belegt, nur 1 von 6 Personen unabhängig (#116, #119); `test_help_lists_all_commands_and_an_example_nfr_03` |
| NFR-04 verständliche Fehler | – | ADR-001, ADR-003, ADR-006 | Meldungen in `model` (Regeln), Ausgabe an je einer Stelle (`cli.run`, `web.handle`) | TC-02, TC-05, TC-12, TC-15, TC-18; `test_message_names_task_and_problem_in_german_nfr_04` |
| NFR-05 keine Daten an andere Rechner (Ausnahme aus CR-04 durch CR-05 entfallen) | QS-4 | ADR-001, ADR-002, ADR-006 | `web.HOST = "127.0.0.1"`; `Handler._is_own_origin`; Sicherheits-Header | `test_server_listens_only_on_localhost_nfr_05`, TC-38 |
| NFR-06 Abdeckung Kernlogik ≥ 80 % | QS-1 | ADR-001, ADR-004, ADR-005 | Attrappen `tests/doubles.py`; Messbereich `pyproject.toml` | `pytest tests/unit --cov`: 100 %; zur Information der ganze Code mit Zweigen (`tests/coverage-gesamt.ini`): 99 % ([Testbericht 3.3](testing/03-testbericht.md#33-testabdeckung)) |
| NFR-07 Linter ohne Fehler | – | ADR-005 | `[tool.ruff]` in `pyproject.toml`, [Coding-Standard](coding-standard.md) | `ruff check .` |
| NFR-08 Windows und Ubuntu | – | ADR-002, ADR-003 | nur Standardbibliothek, `pathlib`, `os.replace` | CI-Matrix in `.github/workflows/ci.yml` (#28) |
| RB-05 Browser und Kommandozeile | – | ADR-006, ADR-003 | `web_main.main` (`todo-web`), `__main__.main` (`todo`) | TC-35; `test_main.py::test_python_dash_m_starts_program` |
| QS-3 Speicher austauschbar | QS-3 | ADR-001, ADR-004 | `service` importiert weder `repo` noch `clock` | AST-Test in `test_service.py` (Abhängigkeitsumkehr) |

## 4 Rückwärts: vom Code zur Anforderung

Jedes Modul lässt sich auf Anforderungen zurückführen. Es gibt kein Modul ohne Anforderung.

| Datei | Schicht | Komponente | Begründet durch |
|---|---|---|---|
| `model.py` | Geschäftslogik | Domain | REQ-02, 03, 06, 08, 10, 13, 18, 23 (`Urgency`, `TaskOverview`); NFR-04 |
| `service.py` | Geschäftslogik | TaskService | REQ-01–21, REQ-24, REQ-25 (`get_overview`); QS-1, QS-3 |
| `repository.py` | Datenzugriff | JsonTaskRepository | REQ-19, REQ-20; NFR-02, NFR-05, NFR-08 |
| `clock.py` | Datenzugriff | SystemClock | REQ-18; QS-1 (austauschbares Datum) |
| `cli.py` | Präsentation | CLI | RB-05; REQ-04, 09, 11, 12, 14, 15, 21, 25 (Ein-/Ausgabe); NFR-03, NFR-04 |
| `__main__.py` | – | Composition Root | RB-05 (Start mit `todo`); ADR-004 |
| `web.py` | Präsentation | Web | REQ-22, REQ-09 (Rückfrage), REQ-11, REQ-12 (`parse_due`), REQ-26 (`/erinnerungen`); NFR-05 |
| `web_views.py` | Präsentation | Web | REQ-22, REQ-14, 15, 18, 21, 23, 24, 25 (Darstellung); NFR-03 |
| `web_main.py` | – | Composition Root | REQ-22, RB-05 (Start mit `todo-web`) |
| `static/style.css` | Präsentation | Web | CR-02 (modernes Design), REQ-23, REQ-24 (Farben, Kacheln), NFR-03 |
| `static/erinnerung.js` | Präsentation (Browser) | Web | REQ-26; ADR-007 |
| `tests/doubles.py` | Test | – | NFR-06, QS-1 |

## 5 Änderungen

| Änderung | Neue/geänderte Anforderungen | Architektur und Entwurf | Code | Tests |
|---|---|---|---|---|
| [CR-01](change-request.md#cr-01-detailanzeige-einer-aufgabe) Detailanzeige | US-12, UC-09, REQ-21, AK-12.1–12.3 | `get_task_info` in `ITaskService`, Befehl `zeigen` (ADR-003), KD 1.3 | `service.get_task_info`, `cli._cmd_show` | TC-30 bis TC-32 |
| [CR-02](change-request.md#cr-02-bedienung-im-browser) Bedienung im Browser | EP-05, US-13, REQ-22, AK-13.1–13.4; RB-05, NFR-03, NFR-05, NFR-06 geändert | Komponente Web, ADR-006, KD 1.3 (Web), SD 2.6, Architektur 2.5 | `web.py`, `web_views.py`, `web_main.py`, `style.css` | `test_web.py`, `test_web_server.py`, `test_web_main.py`; TC-35 bis TC-38 |
| [CR-03](change-request.md#cr-03-dringende-aufgaben-hervorheben-und-erinnern) Dringende Aufgaben hervorheben und erinnern | US-14, US-15, UC-10, REQ-23 bis REQ-26, AK-14.1–15.5; NFR-05 geändert | ADR-007, KD 1.3 (`Urgency`, `TaskOverview`, `get_overview`) | `model.py`, `service.py`, `cli.py`, `web.py`, `web_views.py`, `style.css`, `erinnerung.js` | `test_model.py`, `test_service.py`, `test_web.py`, `test_cli.py`; TC-39 bis TC-49, M-07, M-08 |
| [CR-04](change-request.md#cr-04-erinnerung-per-e-mail) Erinnerung per E-Mail *(durch CR-05 aufgehoben)* | US-16, REQ-27, REQ-28, AK-16.1–16.5; UC-10 und NFR-05 geändert; Won't zurückgenommen | ADR-008, Komponente SmtpMailer, KD 1.3 (`IMailer`, `SmtpMailer`, `MailSettings`) | `mail.py`, `service.py`, `cli.py`, `__main__.py` | `test_mail.py`, `test_service.py`, `test_cli.py`, `test_main.py`; TC-50 bis TC-54; M-09 nicht durchgeführt |
| [CR-05](change-request.md#cr-05-erinnerung-per-e-mail-entfernen) Erinnerung per E-Mail entfernen | US-16, REQ-27, REQ-28 und AK-16.1–16.5 gestrichen; UC-10 und NFR-05 wieder wie vor CR-04; REQ-27 und REQ-28 Won't | ADR-008 aufgehoben; Komponente SmtpMailer und Schnittstelle IMailer entfernt; KD 1.1–1.4 bereinigt, SD 2.7 entfallen; Architektur 2.6 | `mail.py` gelöscht; Teile aus CR-04 in `service.py`, `model.py`, `cli.py`, `__main__.py` entfernt | `test_mail.py` gelöscht; Tests zu AK-16.x in `test_service.py`, `test_cli.py`, `test_main.py` entfernt; TC-50 bis TC-54 und M-09 entfallen |

## 6 Pflege

Bei jeder neuen oder geänderten Anforderung wird die passende Zeile hier ergänzt, zusammen mit dem Change Request ([change-request.md](change-request.md)). Testnamen tragen das Kürzel der Anforderung (`…_req_17`, `…_ak_09_3`, `…_nfr_02`). So lässt sich jede Zeile mit einer Suche im Ordner `tests/` überprüfen. Wird ein Fehler behoben, kommt sein Regressionstest mit der Issue-Nummer in die Zeile der betroffenen Anforderung.
