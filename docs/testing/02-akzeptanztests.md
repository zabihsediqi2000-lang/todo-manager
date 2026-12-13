# 2 Akzeptanztests

Jedes Akzeptanzkriterium aus den [User Stories](../requirements/03-epics-und-user-stories.md) ist ein Testfall. Die Tabelle übernimmt aus jedem AK wörtlich die Ausgangslage (**Gegeben**), die Eingabe (**Wenn**) und das erwartete Ergebnis (**Dann**) und nennt die automatisierten Tests, die es nachweisen. Ein Test gilt für ein AK, wenn sein Kürzel im Testnamen steht.

- **CLI:** `tests/unit/test_cli.py` (Kommandozeile mit Attrappen)
- **Web:** `tests/unit/test_web.py` (Weboberfläche ohne Netzwerk)
- Andere Dateien sind ausgeschrieben.

**Stand:** 13.12.2026 (nach CR-04, Review #74, #84, Benutzbarkeitstest Durchgang 2 und Abschlussdurchsicht #103), Commit dieses Dokuments, Ergebnis aller automatisierten Tests siehe [Testbericht](03-testbericht.md). „bestanden“ heißt: alle genannten Tests laufen grün.

## 2.1 Automatisierte Akzeptanztests

### EP-01 Aufgaben erfassen und pflegen

| TC | AK | Gegeben · Wenn (Eingabe) · Dann (erwartetes Ergebnis) | Test Kommandozeile | Test Weboberfläche | Ergebnis |
|---|---|---|---|---|---|
| TC-01 | AK-01.1 | **Gegeben** eine beliebige Aufgabenliste<br>**Wenn** ich eine Aufgabe mit dem Titel „Hausarbeit abgeben“ anlege<br>**Dann** erscheint sie mit einer neuen ID, Priorität „mittel“ und Status „offen“ in der Liste. | `test_new_creates_task_with_defaults_and_prints_id_ak_01_1` | `test_create_with_defaults_ak_01_1` | bestanden |
| TC-02 | AK-01.2 | **Gegeben** eine beliebige Aufgabenliste<br>**Wenn** ich eine Aufgabe mit leerem Titel anlegen will<br>**Dann** wird keine Aufgabe angelegt und eine Fehlermeldung erscheint. | `test_new_with_empty_title_creates_nothing_ak_01_2` | `test_create_with_empty_title_keeps_input_and_saves_nothing_ak_01_2` | bestanden |
| TC-03 | AK-01.3 | **Gegeben** eine beliebige Aufgabenliste<br>**Wenn** ich beim Anlegen zusätzlich Priorität „hoch“ und Frist „18.12.2026“ angebe<br>**Dann** wird die Aufgabe mit genau diesen Werten gespeichert. | `test_new_with_priority_and_due_ak_01_3` | `test_create_with_priority_and_due_ak_01_3` | bestanden |
| TC-04 | AK-01.4 | **Gegeben** eine beliebige Aufgabenliste<br>**Wenn** ich eine Aufgabe mit dem Titel „␣␣Einkaufen␣“ (mit Leerzeichen am Anfang und Ende) anlege<br>**Dann** wird sie mit dem Titel „Einkaufen“ gespeichert. | `test_new_strips_title_ak_01_4` | `test_create_strips_title_ak_01_4` | bestanden |
| TC-05 | AK-01.5 | **Gegeben** eine beliebige Aufgabenliste<br>**Wenn** ich eine Beschreibung mit 501 Zeichen angebe<br>**Dann** wird keine Aufgabe angelegt und die Höchstlänge von 500 Zeichen wird genannt. | `test_new_with_too_long_description_names_maximum_ak_01_5` | `test_create_with_too_long_description_ak_01_5` | bestanden |
| TC-06 | AK-01.6 | **Gegeben** Aufgaben mit den IDs 1 und 2, von denen ich Aufgabe 2 gelöscht habe<br>**Wenn** ich eine neue Aufgabe anlege<br>**Dann** erhält sie die ID 3 (eine ID wird nie erneut vergeben). | `test_new_after_deleting_last_task_gets_new_id_ak_01_6`; über Neustart: `test_repository.py::test_next_id_survives_reload_ak_01_6` | `test_create_after_delete_gets_new_id_ak_01_6` | bestanden |
| TC-07 | AK-02.1 | **Gegeben** eine Aufgabe mit ID 3<br>**Wenn** ich ihren Titel in „Folien lesen“ ändere<br>**Dann** zeigt die Liste für ID 3 den neuen Titel und alle anderen Felder sind unverändert. | `test_edit_title_keeps_other_fields_ak_02_1` | `test_edit_title_keeps_other_fields_ak_02_1` | bestanden |
| TC-08 | AK-02.2 | **Gegeben** es gibt keine Aufgabe mit ID 99<br>**Wenn** ich ID 99 bearbeiten will<br>**Dann** erscheint eine Fehlermeldung und keine Aufgabe wird verändert. | `test_edit_unknown_id_changes_nothing_ak_02_2` | `test_edit_unknown_id_ak_02_2` | bestanden |
| TC-09 | AK-03.1 | **Gegeben** eine Aufgabe mit ID 2<br>**Wenn** ich das Löschen von ID 2 bestätige<br>**Dann** ist die Aufgabe nicht mehr in der Liste. | `test_delete_after_confirmation_shows_title_and_deletes_ak_03_1` | `test_delete_after_confirmation_ak_03_1` | bestanden |
| TC-10 | AK-03.2 | **Gegeben** eine Aufgabe mit ID 2<br>**Wenn** ich bei der Bestätigungsfrage etwas anderes als „j“ eingebe (z. B. „n“ oder „ja“)<br>**Dann** bleibt die Aufgabe unverändert in der Liste. | `test_delete_with_other_answer_keeps_task_ak_03_2` | `test_delete_cancel_keeps_task_ak_03_2_ak_13_3` | bestanden |

### EP-02 Aufgaben organisieren

| TC | AK | Gegeben · Wenn (Eingabe) · Dann (erwartetes Ergebnis) | Test Kommandozeile | Test Weboberfläche | Ergebnis |
|---|---|---|---|---|---|
| TC-11 | AK-04.1 | **Gegeben** eine Aufgabe mit Priorität „mittel“<br>**Wenn** ich die Priorität auf „hoch“ setze<br>**Dann** zeigt die Liste „hoch“. | `test_edit_priority_ak_04_1` | `test_edit_priority_ak_04_1` | bestanden |
| TC-12 | AK-04.2 | **Gegeben** eine beliebige Aufgabe<br>**Wenn** ich die Priorität „dringend“ eingebe<br>**Dann** wird die Eingabe abgelehnt und die erlaubten Werte werden genannt. | `test_new_with_unknown_priority_names_allowed_values_ak_04_2` | `test_create_with_unknown_priority_ak_04_2` | bestanden |
| TC-13 | AK-04.3 | **Gegeben** eine beliebige Aufgabe<br>**Wenn** ich die Priorität „HOCH“ eingebe<br>**Dann** wird sie akzeptiert und als „hoch“ gespeichert und angezeigt. | `test_new_accepts_priority_in_capitals_ak_04_3` | `test_create_accepts_priority_in_capitals_ak_04_3` | bestanden |
| TC-14 | AK-05.1 | **Gegeben** eine Aufgabe ohne Frist<br>**Wenn** ich die Frist „20.12.2026“ setze<br>**Dann** zeigt die Liste diese Frist an. | `test_edit_sets_due_ak_05_1` | `test_edit_sets_due_ak_05_1` | bestanden |
| TC-15 | AK-05.2 | **Gegeben** eine beliebige Aufgabe<br>**Wenn** ich die Frist „31.02.2026“ eingebe<br>**Dann** wird die Eingabe als ungültiges Datum abgelehnt. | `test_new_with_invalid_due_shows_format_and_example_ak_05_2` | `test_create_with_invalid_due_shows_example_ak_05_2` | bestanden |
| TC-16 | AK-05.3 | **Gegeben** eine Aufgabe mit Frist<br>**Wenn** ich die Frist entferne<br>**Dann** hat die Aufgabe keine Frist mehr. | `test_edit_removes_due_ak_05_3` | `test_edit_empty_due_removes_due_ak_05_3` | bestanden |

| TC-17 | AK-06.1 | **Gegeben** eine offene Aufgabe mit ID 1<br>**Wenn** ich ihren Status auf „erledigt“ setze<br>**Dann** zeigt die Liste für ID 1 den Status „erledigt“. | `test_status_done_ak_06_1` | `test_status_done_and_back_to_list_with_filters_ak_06_1` | bestanden |
| TC-18 | AK-06.2 | **Gegeben** eine beliebige Aufgabe<br>**Wenn** ich den Status „fertig“ eingebe<br>**Dann** wird die Eingabe abgelehnt und die erlaubten Werte „offen“, „in Bearbeitung“, „erledigt“ werden genannt. | `test_status_unknown_value_names_allowed_values_ak_06_2` | `test_status_unknown_value_ak_06_2` | bestanden |
| TC-19 | AK-06.3 | **Gegeben** eine erledigte Aufgabe mit ID 1<br>**Wenn** ich ihren Status auf „offen“ setze<br>**Dann** zeigt die Liste für ID 1 wieder den Status „offen“. | `test_status_reopen_done_task_ak_06_3` | `test_status_reopen_ak_06_3` | bestanden |

### EP-03 Überblick behalten

| TC | AK | Gegeben · Wenn (Eingabe) · Dann (erwartetes Ergebnis) | Test Kommandozeile | Test Weboberfläche | Ergebnis |
|---|---|---|---|---|---|
| TC-20 | AK-07.1 | **Gegeben** drei gespeicherte Aufgaben<br>**Wenn** ich die Liste aufrufe<br>**Dann** sehe ich alle drei mit ID, Titel, Priorität, Frist und Status, aufsteigend nach ID geordnet. | `test_list_shows_table_sorted_by_id_ak_07_1` | `test_list_shows_all_columns_sorted_by_id_ak_07_1` | bestanden |
| TC-21 | AK-07.2 | **Gegeben** keine gespeicherten Aufgaben<br>**Wenn** ich die Liste aufrufe<br>**Dann** erscheint der Hinweis „Keine Aufgaben vorhanden.“ | `test_list_without_tasks_ak_07_2` | `test_list_without_tasks_ak_07_2` | bestanden |
| TC-22 | AK-08.1 | **Gegeben** zwei offene und eine erledigte Aufgabe<br>**Wenn** ich nach Status „offen“ filtere<br>**Dann** sehe ich genau die zwei offenen Aufgaben. | `test_list_filter_by_status_ak_08_1` | `test_list_filter_by_status_ak_08_1` | bestanden |
| TC-23 | AK-08.2 | **Gegeben** Aufgaben mit verschiedenen Prioritäten und Status<br>**Wenn** ich nach Status „offen“ **und** Priorität „hoch“ filtere<br>**Dann** sehe ich nur Aufgaben, die beide Bedingungen erfüllen. | `test_list_filter_by_status_and_priority_ak_08_2` | `test_list_filter_by_status_and_priority_ak_08_2` | bestanden |
| TC-24 | AK-09.1 | **Gegeben** Aufgaben mit den Fristen 20.12., 10.12. und ohne Frist<br>**Wenn** ich nach Frist sortiere<br>**Dann** ist die Reihenfolge 10.12., 20.12., ohne Frist. | `test_list_sort_by_due_ak_09_1` | `test_list_sort_by_due_ak_09_1` | bestanden |
| TC-25 | AK-09.2 | **Gegeben** Aufgaben mit den Prioritäten niedrig, hoch und mittel<br>**Wenn** ich nach Priorität sortiere<br>**Dann** ist die Reihenfolge hoch, mittel, niedrig. | `test_list_sort_by_priority_ak_09_2` | `test_list_sort_by_priority_ak_09_2` | bestanden |
| TC-26 | AK-09.3 | **Gegeben** zwei offene Aufgaben mit den Fristen 20.12. und 10.12. sowie eine erledigte Aufgabe mit Frist 05.12.<br>**Wenn** ich nach Status „offen“ filtere und nach Frist sortiere<br>**Dann** sehe ich genau die zwei offenen Aufgaben in der Reihenfolge 10.12., 20.12. | `test_list_filter_then_sort_ak_09_3` | `test_list_filter_then_sort_ak_09_3` | bestanden |
| TC-27 | AK-10.1 | **Gegeben** heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 09.12.2026<br>**Wenn** ich die Liste aufrufe<br>**Dann** ist diese Aufgabe als „ÜBERFÄLLIG“ gekennzeichnet. | `test_list_marks_overdue_ak_10` (Fall 1) | `test_list_marks_overdue_ak_10` (Fall 1) | bestanden |
| TC-28 | AK-10.2 | **Gegeben** heute ist der 10.12.2026 und eine **erledigte** Aufgabe hat die Frist 09.12.2026<br>**Wenn** ich die Liste aufrufe<br>**Dann** ist sie **nicht** als überfällig gekennzeichnet. | `test_list_marks_overdue_ak_10` (Fall 2) | `test_list_marks_overdue_ak_10` (Fall 2) | bestanden |
| TC-29 | AK-10.3 | **Gegeben** heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 10.12.2026<br>**Wenn** ich die Liste aufrufe<br>**Dann** ist sie **nicht** als überfällig gekennzeichnet. | `test_list_marks_overdue_ak_10` (Fall 3) | `test_list_marks_overdue_ak_10` (Fall 3) | bestanden |
| TC-30 | AK-12.1 | **Gegeben** eine Aufgabe mit ID 1 und der Beschreibung „Belege liegen im Ordner“<br>**Wenn** ich die Aufgabe 1 im Detail anzeige<br>**Dann** sehe ich ID, Titel, Beschreibung, Priorität, Frist und Status dieser Aufgabe. | `test_show_prints_all_fields_ak_12_1` | `test_details_show_all_fields_ak_12_1` | bestanden |
| TC-31 | AK-12.2 | **Gegeben** eine Aufgabe ohne Beschreibung und ohne Frist<br>**Wenn** ich sie im Detail anzeige<br>**Dann** steht bei Beschreibung und Frist jeweils „–“. | `test_show_missing_values_as_dash_ak_12_2` | `test_details_missing_values_as_dash_ak_12_2` | bestanden |
| TC-32 | AK-12.3 | **Gegeben** es gibt keine Aufgabe mit ID 99<br>**Wenn** ich ID 99 im Detail anzeigen will<br>**Dann** erscheint „Aufgabe mit ID 99 nicht gefunden.“ | `test_show_unknown_id_ak_12_3` | `test_details_unknown_id_ak_12_3` | bestanden |

**Dringende Aufgaben und Erinnerung (CR-03).** Farben, Kennzahlen und Systembenachrichtigung gibt es nur in der Weboberfläche; die Kommandozeile zeigt die Erinnerungszeile (AK-15.3).

| TC | AK | Gegeben · Wenn (Eingabe) · Dann (erwartetes Ergebnis) | Test Kommandozeile | Test Weboberfläche | Ergebnis |
|---|---|---|---|---|---|
| TC-39 | AK-14.1 | **Gegeben** heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 10.12.2026<br>**Wenn** ich die Liste aufrufe<br>**Dann** ist die Aufgabe rot markiert und bei der Frist steht „heute“. | – | `test_due_today_is_red_with_text_heute_ak_14_1` | bestanden |
| TC-40 | AK-14.2 | **Gegeben** heute ist der 10.12.2026 und offene Aufgaben haben die Fristen 11.12.2026 und 13.12.2026<br>**Wenn** ich die Liste aufrufe<br>**Dann** sind beide gelb markiert und bei der Frist steht „morgen“ bzw. „in 3 Tagen“. | – | `test_due_soon_is_yellow_ak_14_2` | bestanden |
| TC-41 | AK-14.3 | **Gegeben** heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 14.12.2026<br>**Wenn** ich die Liste aufrufe<br>**Dann** ist sie weder rot noch gelb markiert und bei der Frist steht „in 4 Tagen“. | – | `test_later_due_is_not_colored_ak_14_3` | bestanden |
| TC-42 | AK-14.4 | **Gegeben** heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 05.12.2026<br>**Wenn** ich die Liste aufrufe<br>**Dann** ist sie rot markiert, als „ÜBERFÄLLIG“ gekennzeichnet und bei der Frist steht „seit 5 Tagen“. | – | `test_overdue_is_red_with_mark_and_days_ak_14_4` | bestanden |
| TC-43 | AK-14.5 | **Gegeben** eine erledigte Aufgabe<br>**Wenn** ich die Liste aufrufe<br>**Dann** hat sie einen grünen Haken und ist nicht rot oder gelb markiert, auch wenn ihre Frist vorbei ist. | – | `test_done_task_has_green_check_and_no_warning_ak_14_5` | bestanden |
| TC-44 | AK-14.6 | **Gegeben** 7 Aufgaben, davon 1 erledigt, 1 überfällig, 1 heute fällig und 2 bald fällig<br>**Wenn** ich die Liste aufrufe<br>**Dann** zeigen die Kennzahlen „Offen 6“, „Fällig 2“, „Bald fällig 2“ und „Erledigt 1 / 7“, auch wenn ein Filter gesetzt ist. | – | `test_overview_counts_ignore_filter_ak_14_6` | bestanden |
| TC-45 | AK-15.1 | **Gegeben** eine Aufgabe ist überfällig und eine heute fällig<br>**Wenn** ich die Weboberfläche öffne<br>**Dann** erscheint über der Liste der Hinweis „2 Aufgaben brauchen dich heute: 1 überfällig, 1 heute fällig.“ | – | `test_reminder_lists_due_tasks_ak_15_1` | bestanden |
| TC-46 | AK-15.2 | **Gegeben** keine Aufgabe ist fällig<br>**Wenn** ich die Weboberfläche öffne<br>**Dann** erscheint kein Erinnerungshinweis. | `test_list_without_due_tasks_has_no_reminder` | `test_no_reminder_without_due_tasks_ak_15_2` | bestanden |
| TC-47 | AK-15.3 | **Gegeben** eine Aufgabe ist heute fällig<br>**Wenn** ich `todo liste` aufrufe<br>**Dann** steht vor der Tabelle „Erinnerung: 1 Aufgabe ist fällig (0 überfällig, 1 heute fällig).“ | `test_list_reminds_of_due_task_ak_15_3` | – | bestanden |
| TC-48 | AK-15.4 | **Gegeben** ich habe Systembenachrichtigungen erlaubt und eine Aufgabe „Mama anrufen“ ist heute fällig<br>**Wenn** die Weboberfläche geöffnet ist<br>**Dann** meldet sich das Betriebssystem mit einer Benachrichtigung, die „Mama anrufen“ nennt, an diesem Tag aber nur einmal. | – | `test_reminder_json_for_notifications_req_26` (Server-Teil); Pop-up: M-07 | bestanden |
| TC-49 | AK-15.5 | **Gegeben** ich habe Benachrichtigungen nicht erlaubt oder JavaScript ist abgeschaltet<br>**Wenn** ich die Weboberfläche benutze<br>**Dann** funktionieren alle Funktionen wie bisher und der Hinweis aus AK-15.1 erscheint trotzdem. | – | `test_every_page_loads_reminder_script_but_works_without_it_ak_15_5`, `test_activate_button_is_hidden_until_script_runs` | bestanden |
| TC-50 | AK-16.1 | **Gegeben** die Mail-Einstellungen sind vollständig, heute ist der 10.12.2026 und eine Aufgabe ist überfällig, eine heute fällig<br>**Wenn** ich `todo erinnern --mail` aufrufe<br>**Dann** wird eine E-Mail mit dem Betreff „To-do-Manager: 2 Aufgaben fällig (10.12.2026)“ gesendet, die beide Titel mit Frist nennt, und das System meldet, an welche Adresse sie ging. | `test_remind_mail_sends_and_names_recipient_ak_16_1`, `test_service.py::test_send_reminder_mails_due_tasks_ak_16_1` | – | bestanden (mit Attrappe; echte E-Mail: M-09 nicht durchgeführt) |
| TC-51 | AK-16.2 | **Gegeben** keine Aufgabe ist fällig<br>**Wenn** ich `todo erinnern --mail` aufrufe<br>**Dann** wird keine E-Mail gesendet und das System meldet „Keine fälligen Aufgaben. Es wurde keine E-Mail gesendet.“ | `test_remind_mail_without_due_tasks_sends_nothing_ak_16_2` | – | bestanden |
| TC-52 | AK-16.3 | **Gegeben** die Umgebungsvariable `TODO_MAIL_PASSWORT` fehlt<br>**Wenn** ich `todo erinnern --mail` aufrufe<br>**Dann** nennt die Fehlermeldung `TODO_MAIL_PASSWORT`, es wird keine E-Mail gesendet und der Exit-Code ist 1. | `test_remind_mail_with_missing_settings_ak_16_3`, `test_mail.py::test_missing_settings_are_named_ak_16_3`, `test_main.py::test_remind_mail_without_settings_names_variables_ak_16_3` | – | bestanden |
| TC-53 | AK-16.4 | **Gegeben** der Mailserver lehnt die Anmeldung ab<br>**Wenn** ich `todo erinnern --mail` aufrufe<br>**Dann** meldet das System „E-Mail konnte nicht gesendet werden“ mit der Ursache, der Exit-Code ist 1 und das Passwort erscheint in keiner Ausgabe. | `test_remind_mail_send_error_ak_16_4`, `test_mail.py::test_rejected_login_gives_hint_without_password_ak_16_4` | – | bestanden |
| TC-54 | AK-16.5 | **Gegeben** eine Aufgabe ist fällig<br>**Wenn** ich `todo erinnern` ohne `--mail` aufrufe<br>**Dann** zeigt das System die fälligen Aufgaben im Terminal und sendet keine E-Mail. | `test_remind_shows_due_tasks_without_mail_ak_16_5` | – | bestanden |

### EP-04 Daten sichern

| TC | AK | Gegeben · Wenn (Eingabe) · Dann (erwartetes Ergebnis) | Test Kommandozeile | Test Weboberfläche | Ergebnis |
|---|---|---|---|---|---|
| TC-33 | AK-11.1 | **Gegeben** ich habe eine Aufgabe angelegt und das Programm beendet<br>**Wenn** ich das Programm neu starte und die Liste aufrufe<br>**Dann** ist die Aufgabe mit allen Feldern vorhanden. | `test_main.py::test_task_survives_restart_ak_11_1` (echte Datei, jeder Aufruf ein Neustart) | `test_web_server.py::test_create_and_list_over_http_with_file_ak_11_1` (echte Datei über HTTP) | bestanden |
| TC-34 | AK-11.2 | **Gegeben** es existiert noch kein Datenspeicher (erster Start)<br>**Wenn** ich die Liste aufrufe<br>**Dann** erscheint „Keine Aufgaben vorhanden.“ und es tritt kein Fehler auf. | `test_main.py::test_first_start_without_data_file_ak_11_2` | `test_web_server.py::test_start_page_shows_list_and_form_ak_13_1` (leere Datei, „Keine Aufgaben vorhanden.“) | bestanden |

### EP-05 Im Browser bedienen (CR-02)

| TC | AK | Gegeben · Wenn (Eingabe) · Dann (erwartetes Ergebnis) | Automatisierter Test | Manuell | Ergebnis |
|---|---|---|---|---|---|
| TC-35 | AK-13.1 | **Gegeben** das Programm wurde mit `todo-web` gestartet<br>**Wenn** ich `http://127.0.0.1:8000` im Browser öffne<br>**Dann** sehe ich die Aufgabenliste und ein Formular zum Anlegen. | `test_web_main.py::test_start_prints_address_opens_browser_and_ends_with_ctrl_c_ak_13_1`, `test_web_server.py::test_start_page_shows_list_and_form_ak_13_1` | M-01 | bestanden |
| TC-36 | AK-13.2 | **Gegeben** ich habe im Browser eine Aufgabe angelegt<br>**Wenn** ich danach in der Kommandozeile `todo liste` aufrufe<br>**Dann** erscheint sie dort ebenfalls. | `test_web_server.py::test_task_from_browser_appears_in_command_line_ak_13_2` | M-02 | bestanden |
| TC-37 | AK-13.3 | **Gegeben** ich will im Browser eine Aufgabe löschen<br>**Wenn** ich auf „Löschen“ klicke<br>**Dann** erscheint zuerst eine Rückfrage mit dem Titel, und erst „Ja, löschen“ löscht die Aufgabe. | `test_delete_asks_with_title_before_deleting_req_09`, `test_delete_cancel_keeps_task_ak_03_2_ak_13_3`, `test_delete_after_confirmation_ak_03_1` | M-03 | bestanden |
| TC-38 | AK-13.4 | **Gegeben** der To-do-Manager läuft mit `todo-web`<br>**Wenn** eine fremde Webseite ein Formular an ihn schickt<br>**Dann** wird die Anfrage abgelehnt und nichts gespeichert. | `test_web_server.py::test_post_from_foreign_page_is_rejected_ak_13_4`, `test_request_with_foreign_host_name_is_rejected` | – | bestanden |

**Abdeckung der Akzeptanzkriterien:** 54 von 54 Testfällen (TC-01 bis TC-54) haben automatisierte Tests, alle bestanden. Der manuelle Anteil M-07 (Pop-up im echten Browser, zu TC-48) ist bestanden. M-09 (echte E-Mail, zu TC-50) wurde nicht durchgeführt, weil dafür persönliche Zugangsdaten nötig gewesen wären; der Versand ist nur mit einer Attrappe geprüft. Für die Testfälle vor CR-03 (TC-01 bis TC-34) gibt es je einen Test für **beide** Oberflächen. Die Testfälle aus CR-03 und CR-04 betreffen meist nur eine Oberfläche (Farben und Benachrichtigung nur im Browser, E-Mail nur in der Kommandozeile); dort steht „–“.

## 2.2 Manuelle Abnahmetests im Browser

Die automatisierten Tests prüfen das HTML, das der Server schickt. Ob ein **echter** Browser es richtig darstellt, prüfen nur diese manuellen Tests. Durchführung mit einer leeren Testdatei:

```powershell
$env:TODO_MANAGER_FILE = "$env:TEMP\todo-abnahme.json"
todo-web
```

| ID | AK | Schritte | Erwartetes Ergebnis | Datum, Tester | Ergebnis |
|---|---|---|---|---|---|
| M-01 | AK-13.1 | `todo-web` starten | Browser öffnet `http://127.0.0.1:8000/`; Liste „Keine Aufgaben vorhanden.“ und Formular „Neue Aufgabe“ sichtbar | 09.12.2026, selbst (Chrome) | bestanden |
| M-02 | AK-13.2 | Im Browser „Steuer abgeben“, Priorität hoch, Frist 31.07.2027 anlegen; in einem zweiten Terminal mit derselben Umgebungsvariable `todo liste` | Aufgabe erscheint mit denselben Werten in der Tabelle | 09.12.2026, KI¹ (Chrome) | bestanden |
| M-03 | AK-13.3 | Bei der Aufgabe „Löschen“ klicken, dann „Abbrechen“; erneut „Löschen“, dann „Ja, löschen“ | Rückfrage nennt ID und Titel; nach „Abbrechen“ ist die Aufgabe noch da, nach „Ja, löschen“ weg mit Meldung „Aufgabe 1 gelöscht.“ | 09.12.2026, KI¹ (Chrome) | bestanden |
| M-04 | – (Design, CR-02) | Fenster schmal ziehen (< 720 px); Dunkelmodus des Betriebssystems einschalten | Tabelle wird zu Karten, nichts wird abgeschnitten; Seite erscheint dunkel und gut lesbar | 09.12.2026, KI¹ (Browser der Claude-App, nachgestellt²) | bestanden |
| M-05 | REQ-08, NFR-04 | Adresse `http://127.0.0.1:8000/aufgaben/99` aufrufen | Fehlerseite „Aufgabe mit ID 99 nicht gefunden.“ mit Link zurück | 09.12.2026, KI¹ (Chrome) | bestanden |
| M-06 | – (Betrieb) | im Terminal Strg+C drücken | „Beendet.“; die Seite ist danach nicht mehr erreichbar | 09.12.2026, KI¹ (Terminal der Claude-App) | bestanden |
| M-07 | AK-15.4 (CR-03) | In Chrome oder Edge mit einer Aufgabe, die heute fällig ist: „Erinnerungen am Computer aktivieren“ klicken und erlauben; Seite neu laden; danach ein anderes Fenster in den Vordergrund holen | Windows zeigt eine Benachrichtigung „To-do-Manager: heute fällig“ mit dem Titel; nach dem Neuladen kommt sie **nicht** erneut; Klick darauf öffnet die Aufgabe | 10.12.2026, selbst (Chrome, Windows 11) | bestanden: Benachrichtigung erschien, nach dem Neuladen nicht erneut, Klick öffnete die Aufgabe |
| M-08 | AK-14.1–14.6, AK-15.1 (CR-03) | Mit 7 Beispielaufgaben (überfällig, heute, morgen, in 2 Tagen, in 8 Tagen, ohne Frist, erledigt) die Liste ansehen: breit und schmal, hell und dunkel | rote, gelbe und neutrale Zeilen wie erwartet; grüner Haken bei der erledigten Aufgabe; Kennzahlen „6 / 2 / 2 / 1 von 7“; Hinweis nennt beide fälligen Aufgaben; Knopf „Erinnerungen aktivieren“ nur mit JavaScript sichtbar | 10.12.2026, KI¹ (Browser der Claude-App, nachgestellt²) | bestanden nach zwei Korrekturen (siehe unten) |
| M-09 | AK-16.1 (CR-04) | Mail-Einstellungen nach README eintragen, eine Aufgabe mit Frist heute anlegen, `todo erinnern --mail` aufrufen | Ausgabe „Erinnerung per E-Mail an … gesendet (1 fällig).“; E-Mail mit Betreff „To-do-Manager: 1 Aufgabe fällig (…)“ kommt im Postfach an | 11.12.2026, selbst | **nicht durchgeführt:** Dafür wären die Bestätigung in zwei Schritten und ein Gmail-App-Passwort nötig gewesen; darauf hat der Projektverantwortliche verzichtet. Der Versand ist durch automatische Tests mit einer Attrappe geprüft (TC-50 bis TC-54), nicht mit einem echten Mailserver. |

¹ Auf Wunsch des Projektverantwortlichen von Claude (Claude Code) durchgeführt: Bedienung mit Maus und Tastatur in einem eigenen Tab des echten Chrome, mit einer eigenen, leeren Testdatei; `todo liste` (M-02) und Strg+C (M-06) in einem Terminal. Der Projektverantwortliche hat M-01 selbst durchgeführt und die Ergebnisse nachvollzogen. Siehe [KI-Nutzung](../ki-nutzung.md).

² Fensterbreite 420 px und Dunkelmodus wurden im Browser emuliert, nicht über die Einstellung von Windows. Geprüft wurde zusätzlich, dass kein Element breiter als das Fenster ist.

**Beobachtungen und Funde bei der Durchführung am 09.12.2026 und 10.12.2026**

| Beobachtung | Bewertung | Folge |
|---|---|---|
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

**Ergebnis Durchgang 2: NFR-03 für die Weboberfläche erfüllt.** Alle drei Personen haben die Aufgabe richtig und weit unter 2:00 angelegt; auch die Frist wurde diesmal von allen richtig eingegeben. Die Behebung von #62 hat damit gewirkt. Den Kommandozeilen-Teil von NFR-03 (nur mit `--help`) hat keine Testperson ausprobiert (Schritt 5 ist optional); er ist nur durch automatisierte Tests der Hilfe-Ausgabe belegt (`test_help_*_nfr_03`).
