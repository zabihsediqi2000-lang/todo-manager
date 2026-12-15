# 2 Akzeptanztests

Jedes Akzeptanzkriterium aus den [User Stories](../requirements/03-epics-und-user-stories.md) ist ein Testfall. Je Epic übernimmt die erste Tabelle aus jedem AK wörtlich die Ausgangslage (**Gegeben**), die Eingabe (**Wenn**) und das erwartete Ergebnis (**Dann**). Die zweite Tabelle („Nachweis“) nennt die automatisierten Tests, die den Testfall prüfen. Ein Test gilt für ein AK, wenn sein Kürzel im Testnamen steht.

- **CLI:** `tests/unit/test_cli.py` (Kommandozeile mit Attrappen)
- **Web:** `tests/unit/test_web.py` (Weboberfläche ohne Netzwerk)
- Andere Dateien sind ausgeschrieben.

**Stand:** 14.12.2026 (nach Review #74, #84, Benutzbarkeitstest Durchgang 2, Abschlussdurchsicht #103, CR-05 #110 und Wiederholung der Browsertests #112), Commit dieses Dokuments, Ergebnis aller automatisierten Tests siehe [Testbericht](03-testbericht.md). „bestanden“ heißt: alle genannten Tests laufen grün.

## 2.1 Automatisierte Akzeptanztests

### EP-01 Aufgaben erfassen und pflegen

| TC | AK | Gegeben | Wenn (Eingabe) | Dann (erwartetes Ergebnis) | Ergebnis |
|---|---|---|---|---|---|
| TC-01 | AK-01.1 | eine beliebige Aufgabenliste | ich eine Aufgabe mit dem Titel „Hausarbeit abgeben“ anlege | erscheint sie mit einer neuen ID, Priorität „mittel“ und Status „offen“ in der Liste. | bestanden |
| TC-02 | AK-01.2 | eine beliebige Aufgabenliste | ich eine Aufgabe mit leerem Titel anlegen will | wird keine Aufgabe angelegt und eine Fehlermeldung erscheint. | bestanden |
| TC-03 | AK-01.3 | eine beliebige Aufgabenliste | ich beim Anlegen zusätzlich Priorität „hoch“ und Frist „18.12.2026“ angebe | wird die Aufgabe mit genau diesen Werten gespeichert. | bestanden |
| TC-04 | AK-01.4 | eine beliebige Aufgabenliste | ich eine Aufgabe mit dem Titel „␣␣Einkaufen␣“ (mit Leerzeichen am Anfang und Ende) anlege | wird sie mit dem Titel „Einkaufen“ gespeichert. | bestanden |
| TC-05 | AK-01.5 | eine beliebige Aufgabenliste | ich eine Beschreibung mit 501 Zeichen angebe | wird keine Aufgabe angelegt und die Höchstlänge von 500 Zeichen wird genannt. | bestanden |
| TC-06 | AK-01.6 | Aufgaben mit den IDs 1 und 2, von denen ich Aufgabe 2 gelöscht habe | ich eine neue Aufgabe anlege | erhält sie die ID 3 (eine ID wird nie erneut vergeben). | bestanden |
| TC-07 | AK-02.1 | eine Aufgabe mit ID 3 | ich ihren Titel in „Folien lesen“ ändere | zeigt die Liste für ID 3 den neuen Titel und alle anderen Felder sind unverändert. | bestanden |
| TC-08 | AK-02.2 | es gibt keine Aufgabe mit ID 99 | ich ID 99 bearbeiten will | erscheint eine Fehlermeldung und keine Aufgabe wird verändert. | bestanden |
| TC-09 | AK-03.1 | eine Aufgabe mit ID 2 | ich das Löschen von ID 2 bestätige | ist die Aufgabe nicht mehr in der Liste. | bestanden |
| TC-10 | AK-03.2 | eine Aufgabe mit ID 2 | ich bei der Bestätigungsfrage etwas anderes als „j“ eingebe (z. B. „n“ oder „ja“) | bleibt die Aufgabe unverändert in der Liste. | bestanden |

Nachweis:

| TC | Test Kommandozeile | Test Weboberfläche |
|---|---|---|
| TC-01 | `test_new_creates_task_with_defaults_and_prints_id_ak_01_1` | `test_create_with_defaults_ak_01_1` |
| TC-02 | `test_new_with_empty_title_creates_nothing_ak_01_2` | `test_create_with_empty_title_keeps_input_and_saves_nothing_ak_01_2` |
| TC-03 | `test_new_with_priority_and_due_ak_01_3` | `test_create_with_priority_and_due_ak_01_3` |
| TC-04 | `test_new_strips_title_ak_01_4` | `test_create_strips_title_ak_01_4` |
| TC-05 | `test_new_with_too_long_description_names_maximum_ak_01_5` | `test_create_with_too_long_description_ak_01_5` |
| TC-06 | `test_new_after_deleting_last_task_gets_new_id_ak_01_6`; über Neustart: `test_repository.py::test_next_id_survives_reload_ak_01_6` | `test_create_after_delete_gets_new_id_ak_01_6` |
| TC-07 | `test_edit_title_keeps_other_fields_ak_02_1` | `test_edit_title_keeps_other_fields_ak_02_1` |
| TC-08 | `test_edit_unknown_id_changes_nothing_ak_02_2` | `test_edit_unknown_id_ak_02_2` |
| TC-09 | `test_delete_after_confirmation_shows_title_and_deletes_ak_03_1` | `test_delete_after_confirmation_ak_03_1` |
| TC-10 | `test_delete_with_other_answer_keeps_task_ak_03_2` | `test_delete_cancel_keeps_task_ak_03_2_ak_13_3` |

### EP-02 Aufgaben organisieren

| TC | AK | Gegeben | Wenn (Eingabe) | Dann (erwartetes Ergebnis) | Ergebnis |
|---|---|---|---|---|---|
| TC-11 | AK-04.1 | eine Aufgabe mit Priorität „mittel“ | ich die Priorität auf „hoch“ setze | zeigt die Liste „hoch“. | bestanden |
| TC-12 | AK-04.2 | eine beliebige Aufgabe | ich die Priorität „dringend“ eingebe | wird die Eingabe abgelehnt und die erlaubten Werte werden genannt. | bestanden |
| TC-13 | AK-04.3 | eine beliebige Aufgabe | ich die Priorität „HOCH“ eingebe | wird sie akzeptiert und als „hoch“ gespeichert und angezeigt. | bestanden |
| TC-14 | AK-05.1 | eine Aufgabe ohne Frist | ich die Frist „20.12.2026“ setze | zeigt die Liste diese Frist an. | bestanden |
| TC-15 | AK-05.2 | eine beliebige Aufgabe | ich die Frist „31.02.2026“ eingebe | wird die Eingabe als ungültiges Datum abgelehnt. | bestanden |
| TC-16 | AK-05.3 | eine Aufgabe mit Frist | ich die Frist entferne | hat die Aufgabe keine Frist mehr. | bestanden |
| TC-17 | AK-06.1 | eine offene Aufgabe mit ID 1 | ich ihren Status auf „erledigt“ setze | zeigt die Liste für ID 1 den Status „erledigt“. | bestanden |
| TC-18 | AK-06.2 | eine beliebige Aufgabe | ich den Status „fertig“ eingebe | wird die Eingabe abgelehnt und die erlaubten Werte „offen“, „in Bearbeitung“, „erledigt“ werden genannt. | bestanden |
| TC-19 | AK-06.3 | eine erledigte Aufgabe mit ID 1 | ich ihren Status auf „offen“ setze | zeigt die Liste für ID 1 wieder den Status „offen“. | bestanden |

Nachweis:

| TC | Test Kommandozeile | Test Weboberfläche |
|---|---|---|
| TC-11 | `test_edit_priority_ak_04_1` | `test_edit_priority_ak_04_1` |
| TC-12 | `test_new_with_unknown_priority_names_allowed_values_ak_04_2` | `test_create_with_unknown_priority_ak_04_2` |
| TC-13 | `test_new_accepts_priority_in_capitals_ak_04_3` | `test_create_accepts_priority_in_capitals_ak_04_3` |
| TC-14 | `test_edit_sets_due_ak_05_1` | `test_edit_sets_due_ak_05_1` |
| TC-15 | `test_new_with_invalid_due_shows_format_and_example_ak_05_2` | `test_create_with_invalid_due_shows_example_ak_05_2` |
| TC-16 | `test_edit_removes_due_ak_05_3` | `test_edit_empty_due_removes_due_ak_05_3` |
| TC-17 | `test_status_done_ak_06_1` | `test_status_done_and_back_to_list_with_filters_ak_06_1` |
| TC-18 | `test_status_unknown_value_names_allowed_values_ak_06_2` | `test_status_unknown_value_ak_06_2` |
| TC-19 | `test_status_reopen_done_task_ak_06_3` | `test_status_reopen_ak_06_3` |

### EP-03 Überblick behalten

| TC | AK | Gegeben | Wenn (Eingabe) | Dann (erwartetes Ergebnis) | Ergebnis |
|---|---|---|---|---|---|
| TC-20 | AK-07.1 | drei gespeicherte Aufgaben | ich die Liste aufrufe | sehe ich alle drei mit ID, Titel, Priorität, Frist und Status, aufsteigend nach ID geordnet. | bestanden |
| TC-21 | AK-07.2 | keine gespeicherten Aufgaben | ich die Liste aufrufe | erscheint der Hinweis „Keine Aufgaben vorhanden.“ | bestanden |
| TC-22 | AK-08.1 | zwei offene und eine erledigte Aufgabe | ich nach Status „offen“ filtere | sehe ich genau die zwei offenen Aufgaben. | bestanden |
| TC-23 | AK-08.2 | Aufgaben mit verschiedenen Prioritäten und Status | ich nach Status „offen“ **und** Priorität „hoch“ filtere | sehe ich nur Aufgaben, die beide Bedingungen erfüllen. | bestanden |
| TC-24 | AK-09.1 | Aufgaben mit den Fristen 20.12., 10.12. und ohne Frist | ich nach Frist sortiere | ist die Reihenfolge 10.12., 20.12., ohne Frist. | bestanden |
| TC-25 | AK-09.2 | Aufgaben mit den Prioritäten niedrig, hoch und mittel | ich nach Priorität sortiere | ist die Reihenfolge hoch, mittel, niedrig. | bestanden |
| TC-26 | AK-09.3 | zwei offene Aufgaben mit den Fristen 20.12. und 10.12. sowie eine erledigte Aufgabe mit Frist 05.12. | ich nach Status „offen“ filtere und nach Frist sortiere | sehe ich genau die zwei offenen Aufgaben in der Reihenfolge 10.12., 20.12. | bestanden |
| TC-27 | AK-10.1 | heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 09.12.2026 | ich die Liste aufrufe | ist diese Aufgabe als „ÜBERFÄLLIG“ gekennzeichnet. | bestanden |
| TC-28 | AK-10.2 | heute ist der 10.12.2026 und eine **erledigte** Aufgabe hat die Frist 09.12.2026 | ich die Liste aufrufe | ist sie **nicht** als überfällig gekennzeichnet. | bestanden |
| TC-29 | AK-10.3 | heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 10.12.2026 | ich die Liste aufrufe | ist sie **nicht** als überfällig gekennzeichnet. | bestanden |
| TC-30 | AK-12.1 | eine Aufgabe mit ID 1 und der Beschreibung „Belege liegen im Ordner“ | ich die Aufgabe 1 im Detail anzeige | sehe ich ID, Titel, Beschreibung, Priorität, Frist und Status dieser Aufgabe. | bestanden |
| TC-31 | AK-12.2 | eine Aufgabe ohne Beschreibung und ohne Frist | ich sie im Detail anzeige | steht bei Beschreibung und Frist jeweils „–“. | bestanden |
| TC-32 | AK-12.3 | es gibt keine Aufgabe mit ID 99 | ich ID 99 im Detail anzeigen will | erscheint „Aufgabe mit ID 99 nicht gefunden.“ | bestanden |

Nachweis:

| TC | Test Kommandozeile | Test Weboberfläche |
|---|---|---|
| TC-20 | `test_list_shows_table_sorted_by_id_ak_07_1` | `test_list_shows_all_columns_sorted_by_id_ak_07_1` |
| TC-21 | `test_list_without_tasks_ak_07_2` | `test_list_without_tasks_ak_07_2` |
| TC-22 | `test_list_filter_by_status_ak_08_1` | `test_list_filter_by_status_ak_08_1` |
| TC-23 | `test_list_filter_by_status_and_priority_ak_08_2` | `test_list_filter_by_status_and_priority_ak_08_2` |
| TC-24 | `test_list_sort_by_due_ak_09_1` | `test_list_sort_by_due_ak_09_1` |
| TC-25 | `test_list_sort_by_priority_ak_09_2` | `test_list_sort_by_priority_ak_09_2` |
| TC-26 | `test_list_filter_then_sort_ak_09_3` | `test_list_filter_then_sort_ak_09_3` |
| TC-27 | `test_list_marks_overdue_ak_10` (Fall 1) | `test_list_marks_overdue_ak_10` (Fall 1) |
| TC-28 | `test_list_marks_overdue_ak_10` (Fall 2) | `test_list_marks_overdue_ak_10` (Fall 2) |
| TC-29 | `test_list_marks_overdue_ak_10` (Fall 3) | `test_list_marks_overdue_ak_10` (Fall 3) |
| TC-30 | `test_show_prints_all_fields_ak_12_1` | `test_details_show_all_fields_ak_12_1` |
| TC-31 | `test_show_missing_values_as_dash_ak_12_2` | `test_details_missing_values_as_dash_ak_12_2` |
| TC-32 | `test_show_unknown_id_ak_12_3` | `test_details_unknown_id_ak_12_3` |

**Dringende Aufgaben und Erinnerung (CR-03).** Farben, Kennzahlen und Systembenachrichtigung gibt es nur in der Weboberfläche; die Kommandozeile zeigt die Erinnerungszeile (AK-15.3).

| TC | AK | Gegeben | Wenn (Eingabe) | Dann (erwartetes Ergebnis) | Ergebnis |
|---|---|---|---|---|---|
| TC-39 | AK-14.1 | heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 10.12.2026 | ich die Liste aufrufe | ist die Aufgabe rot markiert und bei der Frist steht „heute“. | bestanden |
| TC-40 | AK-14.2 | heute ist der 10.12.2026 und offene Aufgaben haben die Fristen 11.12.2026 und 13.12.2026 | ich die Liste aufrufe | sind beide gelb markiert und bei der Frist steht „morgen“ bzw. „in 3 Tagen“. | bestanden |
| TC-41 | AK-14.3 | heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 14.12.2026 | ich die Liste aufrufe | ist sie weder rot noch gelb markiert und bei der Frist steht „in 4 Tagen“. | bestanden |
| TC-42 | AK-14.4 | heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 05.12.2026 | ich die Liste aufrufe | ist sie rot markiert, als „ÜBERFÄLLIG“ gekennzeichnet und bei der Frist steht „seit 5 Tagen“. | bestanden |
| TC-43 | AK-14.5 | eine erledigte Aufgabe | ich die Liste aufrufe | hat sie einen grünen Haken und ist nicht rot oder gelb markiert, auch wenn ihre Frist vorbei ist. | bestanden |
| TC-44 | AK-14.6 | 7 Aufgaben, davon 1 erledigt, 1 überfällig, 1 heute fällig und 2 bald fällig | ich die Liste aufrufe | zeigen die Kennzahlen „Offen 6“, „Fällig 2“, „Bald fällig 2“ und „Erledigt 1 / 7“, auch wenn ein Filter gesetzt ist. | bestanden |
| TC-45 | AK-15.1 | eine Aufgabe ist überfällig und eine heute fällig | ich die Weboberfläche öffne | erscheint über der Liste der Hinweis „2 Aufgaben brauchen dich heute: 1 überfällig, 1 heute fällig.“ | bestanden |
| TC-46 | AK-15.2 | keine Aufgabe ist fällig | ich die Weboberfläche öffne | erscheint kein Erinnerungshinweis. | bestanden |
| TC-47 | AK-15.3 | eine Aufgabe ist heute fällig | ich `todo liste` aufrufe | steht vor der Tabelle „Erinnerung: 1 Aufgabe ist fällig (0 überfällig, 1 heute fällig).“ | bestanden |
| TC-48 | AK-15.4 | ich habe Systembenachrichtigungen erlaubt und eine Aufgabe „Mama anrufen“ ist heute fällig | die Weboberfläche geöffnet ist | meldet sich das Betriebssystem mit einer Benachrichtigung, die „Mama anrufen“ nennt, an diesem Tag aber nur einmal. | bestanden |
| TC-49 | AK-15.5 | ich habe Benachrichtigungen nicht erlaubt oder JavaScript ist abgeschaltet | ich die Weboberfläche benutze | funktionieren alle Funktionen wie bisher und der Hinweis aus AK-15.1 erscheint trotzdem. | bestanden |

TC-50 bis TC-54 (AK-16.1 bis AK-16.5, Erinnerung per E-Mail aus CR-04) sind durch [CR-05](../change-request.md#cr-05-erinnerung-per-e-mail-entfernen) entfallen. Die Nummern werden nicht neu vergeben.

Nachweis:

| TC | Test Kommandozeile | Test Weboberfläche |
|---|---|---|
| TC-39 | – | `test_due_today_is_red_with_text_heute_ak_14_1` |
| TC-40 | – | `test_due_soon_is_yellow_ak_14_2` |
| TC-41 | – | `test_later_due_is_not_colored_ak_14_3` |
| TC-42 | – | `test_overdue_is_red_with_mark_and_days_ak_14_4` |
| TC-43 | – | `test_done_task_has_green_check_and_no_warning_ak_14_5` |
| TC-44 | – | `test_overview_counts_ignore_filter_ak_14_6` |
| TC-45 | – | `test_reminder_lists_due_tasks_ak_15_1` |
| TC-46 | `test_list_without_due_tasks_has_no_reminder` | `test_no_reminder_without_due_tasks_ak_15_2` |
| TC-47 | `test_list_reminds_of_due_task_ak_15_3` | – |
| TC-48 | – | `test_reminder_json_for_notifications_req_26` (Server-Teil); Pop-up: M-07 |
| TC-49 | – | `test_every_page_loads_reminder_script_but_works_without_it_ak_15_5`, `test_activate_button_is_hidden_until_script_runs` |

### EP-04 Daten sichern

| TC | AK | Gegeben | Wenn (Eingabe) | Dann (erwartetes Ergebnis) | Ergebnis |
|---|---|---|---|---|---|
| TC-33 | AK-11.1 | ich habe eine Aufgabe angelegt und das Programm beendet | ich das Programm neu starte und die Liste aufrufe | ist die Aufgabe mit allen Feldern vorhanden. | bestanden |
| TC-34 | AK-11.2 | es existiert noch kein Datenspeicher (erster Start) | ich die Liste aufrufe | erscheint „Keine Aufgaben vorhanden.“ und es tritt kein Fehler auf. | bestanden |

Nachweis:

| TC | Test Kommandozeile | Test Weboberfläche |
|---|---|---|
| TC-33 | `test_main.py::test_task_survives_restart_ak_11_1` (echte Datei, jeder Aufruf ein Neustart) | `test_web_server.py::test_create_and_list_over_http_with_file_ak_11_1` (echte Datei über HTTP) |
| TC-34 | `test_main.py::test_first_start_without_data_file_ak_11_2` | `test_web_server.py::test_start_page_shows_list_and_form_ak_13_1` (leere Datei, „Keine Aufgaben vorhanden.“) |

### EP-05 Im Browser bedienen (CR-02)

| TC | AK | Gegeben | Wenn (Eingabe) | Dann (erwartetes Ergebnis) | Ergebnis |
|---|---|---|---|---|---|
| TC-35 | AK-13.1 | das Programm wurde mit `todo-web` gestartet | ich `http://127.0.0.1:8000` im Browser öffne | sehe ich die Aufgabenliste und ein Formular zum Anlegen. | bestanden |
| TC-36 | AK-13.2 | ich habe im Browser eine Aufgabe angelegt | ich danach in der Kommandozeile `todo liste` aufrufe | erscheint sie dort ebenfalls. | bestanden |
| TC-37 | AK-13.3 | ich will im Browser eine Aufgabe löschen | ich auf „Löschen“ klicke | erscheint zuerst eine Rückfrage mit dem Titel, und erst „Ja, löschen“ löscht die Aufgabe. | bestanden |
| TC-38 | AK-13.4 | der To-do-Manager läuft mit `todo-web` | eine fremde Webseite ein Formular an ihn schickt | wird die Anfrage abgelehnt und nichts gespeichert. | bestanden |

Nachweis:

| TC | Automatisierter Test | Manuell |
|---|---|---|
| TC-35 | `test_web_main.py::test_start_prints_address_opens_browser_and_ends_with_ctrl_c_ak_13_1`, `test_web_server.py::test_start_page_shows_list_and_form_ak_13_1` | M-01 |
| TC-36 | `test_web_server.py::test_task_from_browser_appears_in_command_line_ak_13_2` | M-02 |
| TC-37 | `test_delete_asks_with_title_before_deleting_req_09`, `test_delete_cancel_keeps_task_ak_03_2_ak_13_3`, `test_delete_after_confirmation_ak_03_1` | M-03 |
| TC-38 | `test_web_server.py::test_post_from_foreign_page_is_rejected_ak_13_4`, `test_request_with_foreign_host_name_is_rejected` | – |

**Abdeckung der Akzeptanzkriterien:** 49 von 49 Testfällen (TC-01 bis TC-49) haben automatisierte Tests, alle bestanden. Der manuelle Anteil M-07 (Pop-up im echten Browser, zu TC-48) ist bestanden. TC-50 bis TC-54 und M-09 (Erinnerung per E-Mail aus CR-04) sind durch CR-05 entfallen; M-09 war bis dahin nicht durchgeführt. Für die Testfälle vor CR-03 (TC-01 bis TC-34) gibt es je einen Test für **beide** Oberflächen. Die Testfälle aus CR-03 betreffen meist nur eine Oberfläche (Farben und Benachrichtigung nur im Browser, Erinnerungszeile von `todo liste` nur in der Kommandozeile); dort steht „–“.

## 2.2 Manuelle Abnahmetests im Browser

Die automatisierten Tests prüfen das HTML, das der Server schickt. Ob ein **echter** Browser es richtig darstellt, prüfen nur diese manuellen Tests. Durchführung mit einer leeren Testdatei:

```powershell
$env:TODO_MANAGER_FILE = "$env:TEMP\todo-abnahme.json"
todo-web
```

| ID | AK | Schritte | Erwartetes Ergebnis | Datum, Tester | Ergebnis |
|---|---|---|---|---|---|
| M-01 | AK-13.1 | `todo-web` starten | Browser öffnet `http://127.0.0.1:8000/`; Liste „Keine Aufgaben vorhanden.“ und Formular „Neue Aufgabe“ sichtbar | 09.12.2026, selbst (Chrome) | bestanden |
| M-02 | AK-13.2 | Im Browser „Steuer abgeben“, Priorität hoch, Frist 31.07.2027 anlegen; in einem zweiten Terminal mit derselben Umgebungsvariable `todo liste` | Aufgabe erscheint mit denselben Werten in der Tabelle | 09.12.2026, KI¹ (Chrome); wiederholt 14.12.2026³, selbst (Chrome) | beide Male bestanden; am 14.12. mit einem Tippfehler in der Frist (siehe unten) |
| M-03 | AK-13.3 | Bei der Aufgabe „Löschen“ klicken, dann „Abbrechen“; erneut „Löschen“, dann „Ja, löschen“ | Rückfrage nennt ID und Titel; nach „Abbrechen“ ist die Aufgabe noch da, nach „Ja, löschen“ weg mit Meldung „Aufgabe 1 gelöscht.“ | 09.12.2026, KI¹ (Chrome); wiederholt 14.12.2026³, selbst (Chrome) | beide Male bestanden |
| M-04 | – (Design, CR-02) | Fenster schmal ziehen (< 720 px); Dunkelmodus des Betriebssystems einschalten | Tabelle wird zu Karten, nichts wird abgeschnitten; Seite erscheint dunkel und gut lesbar | 09.12.2026, KI¹ (Browser der Claude-App, nachgestellt²); wiederholt 14.12.2026³, KI (Browser der Claude-App, nachgestellt²) | beide Male bestanden |
| M-05 | REQ-08, NFR-04 | Adresse `http://127.0.0.1:8000/aufgaben/99` aufrufen | Fehlerseite „Aufgabe mit ID 99 nicht gefunden.“ mit Link zurück | 09.12.2026, KI¹ (Chrome); wiederholt 14.12.2026³, selbst (Chrome) | beide Male bestanden |
| M-06 | – (Betrieb) | im Terminal Strg+C drücken | „Beendet.“; die Seite ist danach nicht mehr erreichbar | 09.12.2026, KI¹ (Terminal der Claude-App); wiederholt 14.12.2026³, KI (Terminal der Claude-App) | beide Male bestanden |
| M-07 | AK-15.4 (CR-03) | In Chrome oder Edge mit einer Aufgabe, die heute fällig ist: „Erinnerungen am Computer aktivieren“ klicken und erlauben; Seite neu laden; danach ein anderes Fenster in den Vordergrund holen | Windows zeigt eine Benachrichtigung „To-do-Manager: heute fällig“ mit dem Titel; nach dem Neuladen kommt sie **nicht** erneut; Klick darauf öffnet die Aufgabe | 10.12.2026, selbst (Chrome, Windows 11) | bestanden: Benachrichtigung erschien, nach dem Neuladen nicht erneut, Klick öffnete die Aufgabe |
| M-08 | AK-14.1–14.6, AK-15.1 (CR-03) | Mit 7 Beispielaufgaben (überfällig, heute, morgen, in 2 Tagen, in 8 Tagen, ohne Frist, erledigt) die Liste ansehen: breit und schmal, hell und dunkel | rote, gelbe und neutrale Zeilen wie erwartet; grüner Haken bei der erledigten Aufgabe; Kennzahlen „6 / 2 / 2 / 1 von 7“; Hinweis nennt beide fälligen Aufgaben; Knopf „Erinnerungen aktivieren“ nur mit JavaScript sichtbar | 10.12.2026, KI¹ (Browser der Claude-App, nachgestellt²); wiederholt 14.12.2026³, KI (Browser der Claude-App, nachgestellt²) | 10.12.: bestanden nach zwei Korrekturen; 14.12.: Farben, Haken, Kennzahlen und Hinweis bestanden, der Knopf war nur teilweise zu prüfen (beides siehe unten) |
| M-09 | AK-16.1 (CR-04) | – | – | – | **entfallen durch [CR-05](../change-request.md#cr-05-erinnerung-per-e-mail-entfernen):** Die Erinnerung per E-Mail ist entfernt. Bis dahin war der Test nicht durchgeführt (Bestätigung in zwei Schritten und ein Gmail-App-Passwort wären nötig gewesen). |

¹ Am 09. und 10.12.2026 auf Wunsch des Projektverantwortlichen von Claude (Claude Code) durchgeführt: Bedienung mit Maus und Tastatur in einem eigenen Tab des echten Chrome, mit einer eigenen, leeren Testdatei; `todo liste` (M-02) und Strg+C (M-06) in einem Terminal. Der Projektverantwortliche hat M-01 selbst durchgeführt und die Ergebnisse nachvollzogen. Siehe [KI-Nutzung](../ki-nutzung.md).

² Fensterbreite 420 px und Dunkelmodus wurden im Browser emuliert, nicht über die Einstellung von Windows. Geprüft wurde zusätzlich, dass kein Element breiter als das Fenster ist. Am 14.12.2026 ebenso: breit (1280 px) und schmal (420 px), jeweils hell und dunkel.

³ Wiederholung am 14.12.2026 auf dem Stand nach CR-05 (`main` `fed5b38`), weil die erste Durchführung überwiegend von der KI stammte. Claude hat `todo-web` mit der leeren Testdatei im Terminal der Claude-App gestartet und jeden Schritt erklärt. **M-02, M-03 und M-05** hat der Projektverantwortliche selbst in Chrome durchgeführt und die Ergebnisse mit Screenshots belegt; `todo liste` lief dabei in einem Terminal in VS Code mit derselben Testdatei. Bei M-03 lag die Meldung „Aufgabe 1 gelöscht.“ außerhalb des Screenshots; dass die Seite sie oben anzeigt, hat Claude durch einen Abruf der Seite geprüft. Die sieben Beispielaufgaben für M-08 hat der Projektverantwortliche selbst über die Kommandozeile angelegt. **M-04, M-06 und M-08** hat danach auf Wunsch des Projektverantwortlichen Claude durchgeführt: im Browser der Claude-App mit nachgestellter Breite und nachgestelltem Farbschema² und mit Strg+C im Terminal der Claude-App. Die Screenshots aus Chrome zeigen die Seite außerdem im dunklen Farbschema gut lesbar (breites Fenster).

**Beobachtungen und Funde bei der Durchführung am 09.12., 10.12. und 14.12.2026**

| Beobachtung | Bewertung | Folge |
|---|---|---|
| M-02 (14.12.): Frist 31.10.2027 statt 31.07.2027 eingegeben | Tippfehler bei der Eingabe, kein Programmfehler: In der Testdatei stand genau der eingegebene Wert, und `todo liste` zeigte dasselbe wie der Browser | Wert gelassen, denn AK-13.2 verlangt gleiche Werte in beiden Oberflächen. Ein Versuch, die Frist über „Bearbeiten“ zu korrigieren, kam nicht in der Testdatei an; die Ursache ist ungeklärt. Das Bearbeiten im Browser prüfen sieben automatisierte Tests (`test_web.py`, `test_edit_…`), alle grün |
| M-08 (14.12.): kein Knopf „Erinnerungen aktivieren“, stattdessen der Satz „Erinnerungen am Computer sind im Browser blockiert. …“ | kein Fehler: Der Browser der Claude-App blockiert Benachrichtigungen, und für diesen Fall zeigt `erinnerung.js` den Satz statt des Knopfs | Dass der Knopf mit JavaScript erscheint, war so nicht zu sehen; in M-07 am 10.12. war er sichtbar und wurde benutzt. Dass er ohne JavaScript versteckt bleibt, wurde nur am HTML des Servers geprüft (Knopf und Satz tragen `hidden`, die CSS-Regel `[hidden]` versteckt beide), nicht in einem Browser mit abgeschaltetem JavaScript; dazu der Test `test_activate_button_is_hidden_until_script_runs` |
| M-08 (10.12.): Knopf „Erinnerungen aktivieren“ war trotz `hidden` sichtbar, weil `.knopf` `display: inline-flex` setzt | Fehler | in [#68](https://github.com/zabihsediqi2000-lang/todo-manager/issues/68) behoben (`[hidden] { display: none !important; }`), Regressionstest `test_activate_button_is_hidden_until_script_runs` |
| M-08 (10.12.): auf schmalen Bildschirmen hing der Farbstreifen an der ID-Zelle, die ID rutschte unter ihr Etikett | Darstellungsfehler (ID-Breite schon seit CR-02) | in #68 behoben; erneut im Browser geprüft |
| Bei erledigten Aufgaben waren auch „Bearbeiten“ und „Löschen“ durchgestrichen | Fehler | [#43](https://github.com/zabihsediqi2000-lang/todo-manager/issues/43), behoben in PR #44 |
| Status ließ sich scheinbar nicht setzen; Ursache: 7 Kopien von `todo-web` liefen unbemerkt auf Port 8000 | Fehler | [#45](https://github.com/zabihsediqi2000-lang/todo-manager/issues/45), behoben in PR #46; danach erneut geprüft: zweiter Start meldet „Port 8000 ist belegt“ |
| Das Datumsfeld zeigt bei englisch eingestelltem Browser `mm/dd/yyyy`; „08.12.“ wurde als 12. August eingegeben | zunächst als Benutzbarkeitsthema (NFR-03) bewertet, nicht als Programmfehler: das Format bestimmt die Spracheinstellung des Browsers, bei deutscher Einstellung erscheint `tt.mm.jjjj` | im Benutzbarkeitstest gezielt beobachten; dort führte es zu einem falsch gespeicherten Datum und wurde deshalb als Fehler [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62) behoben (siehe 2.3) |

## 2.3 Benutzbarkeitstest (NFR-03)

**Ziel:** Alle 3 Testpersonen, die das Programm nicht kennen, legen **ohne Anleitung** in der Weboberfläche innerhalb von **2 Minuten** eine Aufgabe mit Priorität und Frist an.

**Ablauf:**

1. Programm mit leerer Testdatei starten (wie in 2.2), Browser ist offen.
2. Aufgabe vorlesen: *„Lege die Aufgabe ‚Zahnarzt anrufen‘ mit der Priorität hoch und der Frist 15.01.2027 an.“*
3. Zeit ab dem Ende des Satzes stoppen; keine Hilfe geben, keine Fragen beantworten.
4. Erfolgreich, wenn die Aufgabe mit allen drei Werten in der Liste steht. Zeit und Beobachtungen notieren (Zögern, Fehlklicks, Fragen).
5. Optional dieselbe Aufgabe in der Kommandozeile nur mit `todo --help` (zweiter Teil von NFR-03).

| Person (anonym) | Vorkenntnis | Oberfläche | Zeit | Erfolgreich? | Beobachtungen |
|---|---|---|---|---|---|
| P1 | nutzt den Computer manchmal; Programm vorher nicht gesehen | Browser | 0:40 | ja | zögerte kurz beim Datumsfeld (`mm/dd/yyyy`), gab die Frist dann richtig ein |
| P2 | nutzt den Computer viel; **hat bei P1 zugeschaut** | Browser | 0:12 | ja | keine Beobachtung notiert. Die kurze Zeit ist wegen des Zuschauens nur eingeschränkt aussagekräftig |
| P3 | nutzt den Computer manchmal; Programm vorher nicht gesehen | Browser | 0:20 | **nein** | Frist als **01.12.2027** statt 15.01.2027 gespeichert: das Datumsfeld erwartete `mm/dd/yyyy`. P3 bemerkte das falsche Datum, korrigierte es aber nicht ([#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62)) |

Durchgeführt am 09.12.2026 vom Projektverantwortlichen mit drei Personen aus seinem Umfeld, im Chrome des Entwicklungsrechners (Sprache Englisch), jede Person mit eigener, leerer Testdatei. Zeiten mit der Stoppuhr gemessen, Ergebnis zusätzlich in der jeweiligen Datendatei geprüft.

**Auswertung:** NFR-03 ist erfüllt, wenn alle drei Zeilen „ja“ und eine Zeit ≤ 2:00 haben. Gefundene Probleme werden als Issue mit Label `bug` (oder als Verbesserung) angelegt und im [Testbericht](03-testbericht.md) eingetragen.

**Ergebnis Durchgang 1 (09.12.2026): NFR-03 nicht erfüllt.** Alle drei Personen waren deutlich unter 2:00, aber P3 hat die Aufgabe nicht richtig erledigt. Ursache war das Datumsfeld des Browsers (`type=date`): Sein Format hängt von der Spracheinstellung des Browsers ab, und ein gewohnt eingetipptes Datum wurde ohne Warnung zu einem anderen, gültigen Datum. Schon P1 hatte an derselben Stelle gezögert. Außerdem ist P2 nur eingeschränkt aussagekräftig, weil P2 bei P1 zugeschaut hatte.

**Folge:** Fehler [#62](https://github.com/zabihsediqi2000-lang/todo-manager/issues/62) angelegt und behoben. Die Frist ist jetzt ein Textfeld mit der Beschriftung „Frist (TT.MM.JJJJ)“ und dem Beispiel „z. B. 31.07.2027“, wie in der Kommandozeile. Ein ungültiges Datum wird mit Fehlermeldung abgelehnt (AK-05.2). Ein **zweiter Durchgang** mit drei neuen Personen, die das Programm nicht kennen und nicht zuschauen, folgte am 13.12.2026.

**Durchgang 2 (13.12.2026, [#86](https://github.com/zabihsediqi2000-lang/todo-manager/issues/86))**

| Person (anonym) | Vorkenntnis | Oberfläche | Zeit | Erfolgreich? | Beobachtungen |
|---|---|---|---|---|---|
| P1 | nutzt den Computer oft; Programm vorher nicht gesehen | Browser | 0:10 | ja | keine Auffälligkeiten notiert |
| P2 | nutzt den Computer, aber nicht viel; Programm vorher nicht gesehen | Browser | 0:26 | ja | hat sich vor dem Ausfüllen alles genau angesehen |
| P3 | nutzt den Computer (Umfang nicht genauer angegeben); Programm vorher nicht gesehen | Browser | 0:12 | ja | hat alles schnell erledigt |

Durchgeführt vom Projektverantwortlichen mit drei **neuen** Personen, die nicht bei den anderen zugeschaut haben, im Chrome des Entwicklungsrechners (Sprache Englisch, wie in Durchgang 1). Jede Person hatte eine eigene, leere Testdatei (vorbereitet von der KI, je ein `todo-web` auf Port 8101 bis 8103). Zeiten mit der Stoppuhr gemessen; die KI hat danach in allen drei Datendateien geprüft, dass Titel „Zahnarzt anrufen“, Priorität `hoch` und Frist `2027-01-15` gespeichert sind.

**Ergebnis Durchgang 2: NFR-03 für die Weboberfläche erfüllt.** Alle drei Personen haben die Aufgabe richtig und weit unter 2:00 angelegt; auch die Frist wurde diesmal von allen richtig eingegeben. Die Behebung von #62 hat damit gewirkt. Den Kommandozeilen-Teil von NFR-03 (nur mit `--help`) hat in Durchgang 2 keine Testperson ausprobiert (Schritt 5 ist optional). Er wurde am 15.12.2026 in einem eigenen Durchgang nachgeholt (siehe unten).

**Durchgang 3: Kommandozeile (15.12.2026, [#116](https://github.com/zabihsediqi2000-lang/todo-manager/issues/116))**

Ablauf wie oben, aber ohne Browser. Jede Person saß vor einem Terminal in VS Code mit aktivierter Umgebung, eigener leerer Testdatei (`TODO_MANAGER_FILE`) und geleertem Bildschirm samt geleerter Befehlsliste (Ausnahme P4). Vorgelesen wurde: *„Lege mit dem Programm todo die Aufgabe ‚Zahnarzt anrufen‘ mit der Priorität hoch und der Frist 15.01.2027 an. Hilfe bekommst du mit todo --help.“*

| Person (anonym) | Vorkenntnis | Oberfläche | Zeit | Erfolgreich? | unabhängig? | Beobachtungen |
|---|---|---|---|---|---|---|
| P1 | hat Erfahrung mit Computern | Kommandozeile | 0:20 | ja | ja | rief zuerst `todo --help` auf und tippte dann `todo neu "Zahnarzt anrufen" -p hoch -f 15.01.2027` nach dem Beispiel aus der Hilfe |
| P2 | hat Erfahrung mit Computern | Kommandozeile | 0:18 | ja | **nein** | ohne `--help` direkt den richtigen Befehl. **Kannte den Befehl vorher** (vom Projektverantwortlichen auf Nachfrage bestätigt) |
| P3 | hat Erfahrung mit Computern | Kommandozeile | 0:10 | ja | **nein** | ohne `--help` direkt den richtigen Befehl. **Kannte den Befehl vorher** (bestätigt) |
| P4 | nicht notiert | Kommandozeile | nicht notiert | ja | **nicht belegbar** | Bildschirm vorher nicht geleert; ohne `--help` direkt genau derselbe Befehl. Wer ihn eingegeben hat, ist nicht geklärt |
| P5 | nicht notiert | Kommandozeile | nicht notiert | ja | **nicht belegbar** | vor dem Test stand schon eine Ausgabe von `todo --help` im Terminal (wer sie aufgerufen hat, ist nicht geklärt), danach wurde der Bildschirm geleert; im Test dann ohne `--help` direkt genau derselbe Befehl |
| P6 | nicht notiert | Kommandozeile | nicht notiert | ja | **nein** | nachgetragen ([#119](https://github.com/zabihsediqi2000-lang/todo-manager/issues/119)): gab ohne `--help` direkt genau denselben Befehl ein; `todo --help` folgte erst **danach**, und danach wurde dieselbe Aufgabe ein zweites Mal angelegt. Der Befehl stammt also nicht aus der Hilfe |

Durchgeführt vom Projektverantwortlichen. Die KI hat die Befehle zum Einrichten jedes Terminals vorgegeben, jede Einrichtung per Screenshot geprüft und danach in allen sechs Testdateien geprüft, dass Titel „Zahnarzt anrufen“, Priorität `hoch` und Frist `2027-01-15` gespeichert sind.

**Mängel im Ablauf (offen benannt):**

- Der Projektverantwortliche hat Claude während der Durchgänge von P1 und P2 nach dem richtigen Befehl gefragt, und Claude hat ihn genannt. Laut Projektverantwortlichem haben P1 und P2 den Befehl trotzdem nicht von ihm bekommen. Bei P2 hat der Projektverantwortliche später bestätigt, dass P2 den Befehl vorher kannte.
- Der Befehl war ab da im Chat mit Claude auf dem Entwicklungsrechner sichtbar, und die Personen waren nicht räumlich getrennt. P2 und P3 kannten den Befehl laut Projektverantwortlichem vorher, bei P4 und P5 lässt sich das nicht ausschließen. Alle vier tippten ihn Zeichen für Zeichen gleich und ohne die Hilfe aufzurufen; ebenso P6.
- Vor P5 hat der Projektverantwortliche Claude erneut nach dem Befehl gefragt; Claude hat ihn diesmal nicht genannt.
- Ein weiterer Versuch am selben Tag (Testdatei für P7, neue Aufgabe „Auto anmelden“, Priorität niedrig, Frist 03.03.2027, damit der bekannte Befehl nicht mehr passt) ist **nicht gewertet**: Der Bildschirm war nicht geleert, und angelegt wurde die alte Aufgabe „Zahnarzt anrufen“. Danach hat der Projektverantwortliche das Testen beendet.
- Alle Personen mit notierter Vorkenntnis haben Erfahrung mit Computern; über Personen ohne Erfahrung sagt der Durchgang nichts.

**Ergebnis Durchgang 3: NFR-03 für die Kommandozeile nicht belegt.** Unabhängig ist nur P1: In 0:20 und allein mit der Hilfe-Ausgabe wurde die Aufgabe richtig angelegt. Das spricht dafür, dass Hilfe und Beispiel ausreichen. Gefordert sind aber drei unabhängige Personen. Für die Kommandozeile bleibt NFR-03 deshalb nur durch eine unabhängige Person und die automatisierten Tests der Hilfe-Ausgabe (`test_help_*_nfr_03`) belegt. **Lehre für einen nächsten Test:** Die Testleitung darf die Lösung während des Tests nicht nachfragen. Die Personen warten getrennt und sehen weder den Bildschirm noch den Chat vorher.
