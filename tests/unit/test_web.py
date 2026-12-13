"""Tests für die Weboberfläche (web.py, web_views.py, CR-02).

``WebInterface.handle`` wird direkt aufgerufen, ohne Netzwerk und ohne Browser. Der
``TaskService`` arbeitet mit den Attrappen ``InMemoryTaskRepository`` und ``FixedClock``.
Die Tests folgen den Akzeptanzkriterien wie die Tests der Kommandozeile.

Teststufe: Unit-Test (Testkonzept 1.2).

Entstanden am 08.12.2026 (#26, v0.3); Regressionstest für das Datumsformat aus #62.
"""

import json
import re
from datetime import date

import pytest

from doubles import FixedClock, InMemoryTaskRepository
from todo_manager.model import Priority, Status, StorageError, Task
from todo_manager.service import TaskService
from todo_manager.web import WebInterface, parse_due

TODAY = date(2026, 12, 10)


class Browser:
    """Schickt Anfragen an die Weboberfläche und folgt Weiterleitungen wie ein Browser."""

    def __init__(self, tasks: list[Task] | None = None):
        self.repository = InMemoryTaskRepository(tasks)
        self.web = WebInterface(TaskService(self.repository, FixedClock(TODAY)))

    def get(self, target: str):
        return self.web.handle("GET", target)

    def post(self, target: str, **form: str):
        return self.web.handle("POST", target, form)

    def post_and_follow(self, target: str, **form: str):
        response = self.post(target, **form)
        assert response.status == 303, response.body
        return self.get(response.headers["Location"])

    def stored(self, task_id: int) -> Task:
        return self.repository.load().get(task_id)

    def stored_ids(self) -> list[int]:
        return [task.id for task in self.repository.load().all()]


def text(html: str) -> str:
    """Sichtbarer Text einer Seite ohne Tags, Leerraum zusammengefasst."""
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def row_titles(html: str) -> list[str]:
    """Titel der Tabellenzeilen in der angezeigten Reihenfolge."""
    return re.findall(r'<a href="/aufgaben/\d+">([^<]*)</a>', html)


# --- Liste (UC-05, UC-07, UC-08) ----------------------------------------------------------


def test_list_without_tasks_ak_07_2():
    response = Browser().get("/")
    assert response.status == 200
    assert "Keine Aufgaben vorhanden." in response.body


def test_list_shows_all_columns_sorted_by_id_ak_07_1():
    browser = Browser(
        [
            Task(2, "Einkaufen", priority=Priority.LOW, due=date(2026, 12, 20)),
            Task(1, "Steuer abgeben", priority=Priority.HIGH),
            Task(3, "Folien lesen", status=Status.IN_PROGRESS),
        ]
    )
    body = browser.get("/").body
    assert row_titles(body) == ["Steuer abgeben", "Einkaufen", "Folien lesen"]
    page = text(body)
    for column in ("ID", "Titel", "Priorität", "Frist", "Status"):
        assert column in page
    assert "20.12.2026" in page
    assert "niedrig" in page


def test_list_filter_by_status_ak_08_1():
    browser = Browser([Task(1, "A"), Task(2, "B", status=Status.DONE), Task(3, "C")])
    assert row_titles(browser.get("/?status=offen").body) == ["A", "C"]


def test_list_filter_then_sort_ak_09_3():
    browser = Browser(
        [
            Task(1, "20.12.", due=date(2026, 12, 20)),
            Task(2, "10.12.", due=date(2026, 12, 10)),
            Task(3, "erledigt", due=date(2026, 12, 5), status=Status.DONE),
        ]
    )
    body = browser.get("/?status=offen&sortieren=frist").body
    assert row_titles(body) == ["10.12.", "20.12."]


def test_list_filter_by_status_and_priority_ak_08_2():
    browser = Browser(
        [
            Task(1, "A", priority=Priority.HIGH),
            Task(2, "B", priority=Priority.HIGH, status=Status.DONE),
            Task(3, "C", priority=Priority.LOW),
            Task(4, "D", priority=Priority.HIGH),
        ]
    )
    body = browser.get("/?status=offen&prioritaet=hoch").body
    assert row_titles(body) == ["A", "D"]


def test_list_filter_without_match_ak_08():
    body = Browser([Task(1, "A")]).get("/?status=erledigt").body
    assert "Keine Aufgaben passend zum Filter." in body


def test_list_sort_by_due_ak_09_1():
    browser = Browser(
        [
            Task(1, "20.12.", due=date(2026, 12, 20)),
            Task(2, "10.12.", due=date(2026, 12, 10)),
            Task(3, "ohne"),
        ]
    )
    assert row_titles(browser.get("/?sortieren=frist").body) == ["10.12.", "20.12.", "ohne"]


def test_list_sort_by_priority_ak_09_2():
    browser = Browser(
        [
            Task(1, "niedrig", priority=Priority.LOW),
            Task(2, "hoch", priority=Priority.HIGH),
            Task(3, "mittel", priority=Priority.MEDIUM),
        ]
    )
    body = browser.get("/?sortieren=prioritaet").body
    assert row_titles(body) == ["hoch", "mittel", "niedrig"]


def test_list_keeps_selected_filters_in_form():
    body = Browser().get("/?status=erledigt&sortieren=frist").body
    assert '<option value="erledigt" selected>' in body
    assert '<option value="frist" selected>' in body


def test_list_with_unknown_status_filter_names_allowed_values():
    response = Browser().get("/?status=fertig")
    assert response.status == 400
    assert "Erlaubt: offen, in Bearbeitung, erledigt." in response.body


@pytest.mark.parametrize(
    ("due", "status", "overdue"),
    [
        (date(2026, 12, 9), Status.OPEN, True),  # AK-10.1
        (date(2026, 12, 9), Status.DONE, False),  # AK-10.2
        (date(2026, 12, 10), Status.OPEN, False),  # AK-10.3
    ],
)
def test_list_marks_overdue_ak_10(due, status, overdue):
    body = Browser([Task(1, "A", due=due, status=status)]).get("/").body
    assert ("ÜBERFÄLLIG" in body) is overdue


def test_user_input_is_escaped_and_never_executed():
    body = Browser([Task(1, '<script>alert("x")</script>')]).get("/").body
    assert "<script>" not in body
    assert "&lt;script&gt;" in body


# --- Anlegen (UC-01) ----------------------------------------------------------------------


def test_create_with_defaults_ak_01_1():
    browser = Browser()
    response = browser.post("/aufgaben", titel="Hausarbeit abgeben", prioritaet="", frist="")
    assert response.status == 303
    assert response.headers["Location"] == "/?erfolg=angelegt&id=1"
    assert browser.stored(1) == Task(1, "Hausarbeit abgeben", "", Priority.MEDIUM, None)


def test_create_shows_success_message_req_04():
    body = Browser().post_and_follow("/aufgaben", titel="A").body
    assert "Aufgabe 1 angelegt." in body


def test_create_with_priority_and_due_ak_01_3():
    """Frist so, wie sie im Textfeld „Frist (TT.MM.JJJJ)“ eingegeben wird (#62)."""
    browser = Browser()
    browser.post("/aufgaben", titel="A", prioritaet="hoch", frist="18.12.2026", beschreibung="B")
    assert browser.stored(1) == Task(1, "A", "B", Priority.HIGH, date(2026, 12, 18))


def test_create_accepts_priority_in_capitals_ak_04_3():
    browser = Browser()
    browser.post("/aufgaben", titel="A", prioritaet="HOCH")
    assert browser.stored(1).priority is Priority.HIGH
    assert "Priorität hoch" in text(browser.get("/aufgaben/1").body)


def test_create_strips_title_ak_01_4():
    browser = Browser()
    browser.post("/aufgaben", titel="  Einkaufen ")
    assert browser.stored(1).title == "Einkaufen"


@pytest.mark.parametrize("title", ["", "   "])
def test_create_with_empty_title_keeps_input_and_saves_nothing_ak_01_2(title):
    browser = Browser()
    response = browser.post("/aufgaben", titel=title, beschreibung="Notiz", prioritaet="hoch")
    assert response.status == 400
    assert "Der Titel darf nicht leer sein." in response.body
    assert ">Notiz</textarea>" in response.body
    assert '<option value="hoch" selected>' in response.body
    assert browser.stored_ids() == []


def test_create_with_too_long_description_ak_01_5():
    browser = Browser()
    response = browser.post("/aufgaben", titel="A", beschreibung="x" * 501)
    assert response.status == 400
    assert "500 Zeichen" in response.body
    assert browser.stored_ids() == []


def test_due_field_asks_for_german_format_not_browser_date_field():
    """Regression #62: ``type=date`` vertauschte bei englischem Browser Tag und Monat."""
    body = Browser().get("/").body
    field = re.search(r"<input name=\"frist\"[^>]*>", body)
    assert field is not None
    assert 'type="date"' not in body
    assert "Frist (TT.MM.JJJJ)" in body
    assert 'placeholder="z. B. 31.07.2027"' in field.group()


def test_due_typed_as_day_month_year_is_stored_correctly():
    """Regression #62: die Eingabe aus dem Benutzbarkeitstest ergibt den 15. Januar."""
    browser = Browser()
    browser.post("/aufgaben", titel="Zahnarzt anrufen", prioritaet="hoch", frist="15.01.2027")
    assert browser.stored(1).due == date(2027, 1, 15)


def test_create_with_invalid_due_shows_example_ak_05_2():
    browser = Browser()
    response = browser.post("/aufgaben", titel="A", frist="31.02.2026")
    assert response.status == 400
    assert "Ungültige Frist „31.02.2026“" in response.body
    assert "TT.MM.JJJJ, z. B. 31.07.2027" in response.body


def test_create_with_unknown_priority_ak_04_2():
    response = Browser().post("/aufgaben", titel="A", prioritaet="dringend")
    assert response.status == 400
    assert "Erlaubt: hoch, mittel, niedrig." in response.body


def test_create_after_delete_gets_new_id_ak_01_6():
    browser = Browser([Task(1, "A"), Task(2, "B")])
    browser.post("/aufgaben/2/loeschen")
    assert browser.post("/aufgaben", titel="C").headers["Location"].endswith("id=3")


# --- Details (UC-09) ----------------------------------------------------------------------


def test_details_show_all_fields_ak_12_1():
    browser = Browser(
        [Task(1, "Steuer abgeben", "Belege liegen im Ordner", Priority.HIGH, date(2027, 7, 31))]
    )
    page = text(browser.get("/aufgaben/1").body)
    assert "ID 1 Titel Steuer abgeben Beschreibung Belege liegen im Ordner" in page
    assert "Priorität hoch Frist 31.07.2027 in 233 Tagen Status offen" in page  # REQ-23


def test_details_missing_values_as_dash_ak_12_2():
    page = text(Browser([Task(1, "A")]).get("/aufgaben/1").body)
    assert "Beschreibung – Priorität" in page
    assert "Frist – Status" in page


def test_details_unknown_id_ak_12_3():
    response = Browser().get("/aufgaben/99")
    assert response.status == 404
    assert "Aufgabe mit ID 99 nicht gefunden." in response.body


def test_details_mark_overdue_req_21():
    body = Browser([Task(1, "A", due=date(2026, 12, 9))]).get("/aufgaben/1").body
    assert "ÜBERFÄLLIG" in body


# --- Bearbeiten (UC-02) -------------------------------------------------------------------

ORIGINAL = Task(3, "Steuer", "Belege", Priority.MEDIUM, date(2027, 7, 31), Status.IN_PROGRESS)


def test_edit_form_is_prefilled():
    body = Browser([ORIGINAL]).get("/aufgaben/3/bearbeiten").body
    assert 'value="Steuer"' in body
    assert ">Belege</textarea>" in body
    assert 'value="31.07.2027"' in body
    assert '<option value="mittel" selected>' in body


def edit_form(**changes: str) -> dict[str, str]:
    """Formular so, wie der Browser es mit den vorausgefüllten Werten abschickt."""
    form = {"titel": "Steuer", "beschreibung": "Belege", "prioritaet": "mittel"}
    form["frist"] = "31.07.2027"
    return form | changes


def test_edit_title_keeps_other_fields_ak_02_1():
    browser = Browser([ORIGINAL])
    body = browser.post_and_follow("/aufgaben/3/bearbeiten", **edit_form(titel="Folien lesen")).body
    assert "Aufgabe 3 geändert." in body
    assert browser.stored(3) == Task(
        3, "Folien lesen", "Belege", Priority.MEDIUM, date(2027, 7, 31), Status.IN_PROGRESS
    )


def test_edit_unknown_id_ak_02_2():
    browser = Browser([ORIGINAL])
    response = browser.post("/aufgaben/99/bearbeiten", **edit_form())
    assert response.status == 404
    assert browser.repository.save_count == 0


def test_edit_priority_ak_04_1():
    browser = Browser([ORIGINAL])
    browser.post("/aufgaben/3/bearbeiten", **edit_form(prioritaet="hoch"))
    assert browser.stored(3).priority is Priority.HIGH


def test_edit_sets_due_ak_05_1():
    browser = Browser([Task(1, "A")])
    browser.post(
        "/aufgaben/1/bearbeiten",
        titel="A",
        beschreibung="",
        prioritaet="mittel",
        frist="2026-12-20",
    )
    assert browser.stored(1).due == date(2026, 12, 20)
    assert "20.12.2026" in browser.get("/").body


def test_edit_empty_due_removes_due_ak_05_3():
    browser = Browser([ORIGINAL])
    browser.post("/aufgaben/3/bearbeiten", **edit_form(frist=""))
    assert browser.stored(3).due is None


def test_edit_invalid_title_shows_form_again():
    browser = Browser([ORIGINAL])
    response = browser.post("/aufgaben/3/bearbeiten", **edit_form(titel=" "))
    assert response.status == 400
    assert "Der Titel darf nicht leer sein." in response.body
    assert browser.repository.save_count == 0


# --- Status (UC-04) -----------------------------------------------------------------------


def test_status_done_and_back_to_list_with_filters_ak_06_1():
    browser = Browser([Task(1, "A")])
    response = browser.post(
        "/aufgaben/1/status", status="erledigt", zurueck_status="offen", zurueck_sortieren="frist"
    )
    assert browser.stored(1).status is Status.DONE
    assert response.headers["Location"] == "/?status=offen&sortieren=frist&erfolg=status&id=1"
    assert "Status von Aufgabe 1: erledigt." in browser.get(response.headers["Location"]).body


def test_status_reopen_ak_06_3():
    browser = Browser([Task(1, "A", status=Status.DONE)])
    browser.post("/aufgaben/1/status", status="offen")
    assert browser.stored(1).status is Status.OPEN


def test_status_unknown_value_ak_06_2():
    browser = Browser([Task(1, "A")])
    response = browser.post("/aufgaben/1/status", status="fertig")
    assert response.status == 400
    assert "Erlaubt: offen, in Bearbeitung, erledigt." in response.body


def test_status_message_for_deleted_task_is_omitted():
    body = Browser().get("/?erfolg=status&id=5").body
    assert "Status von Aufgabe" not in body


# --- Löschen (UC-03) ----------------------------------------------------------------------


def test_delete_asks_with_title_before_deleting_req_09():
    browser = Browser([Task(2, "Einkaufen")])
    response = browser.get("/aufgaben/2/loeschen")
    assert "Aufgabe 2 „Einkaufen“ wirklich löschen?" in response.body
    assert browser.stored_ids() == [2]


def test_delete_cancel_keeps_task_ak_03_2_ak_13_3():
    browser = Browser([Task(2, "Einkaufen")])
    body = browser.get("/aufgaben/2/loeschen").body
    # Nur „Ja, löschen“ schickt das Formular ab; „Abbrechen“ führt ohne Formular zur Liste.
    assert '<button class="knopf gefahr voll" type="submit">Ja, löschen</button>' in body
    assert '<a class="knopf leise" href="/">Abbrechen</a>' in body
    assert "Einkaufen" in browser.get("/").body
    assert browser.repository.save_count == 0


def test_delete_after_confirmation_ak_03_1():
    browser = Browser([Task(2, "Einkaufen")])
    body = browser.post_and_follow("/aufgaben/2/loeschen").body
    assert "Aufgabe 2 gelöscht." in body
    assert browser.stored_ids() == []


def test_delete_unknown_id_req_08():
    response = Browser().post("/aufgaben/7/loeschen")
    assert response.status == 404
    assert "Aufgabe mit ID 7 nicht gefunden." in response.body


# --- Dringende Aufgaben und Erinnerung (CR-03, US-14, US-15) -------------------------------

# Beispiel aus AK-14.6, heute ist der 10.12.2026
CR03_TASKS = [
    Task(1, "Steuer abgeben", due=date(2026, 12, 5)),
    Task(2, "Zimmer aufräumen", due=date(2026, 12, 1), status=Status.DONE),
    Task(3, "Einkaufen", due=date(2026, 12, 13)),
    Task(4, "Hausarbeit", due=date(2026, 12, 14)),
    Task(5, "Mama anrufen", due=TODAY),
    Task(6, "Lesen"),
    Task(7, "Bewerbung", due=date(2026, 12, 11)),
]


def row(html: str, task_id: int) -> str:
    """HTML einer Tabellenzeile; die ID steht in der ersten Zelle."""
    match = re.search(
        rf'<tr[^>]*>\s*<td class="id" data-label="ID">{task_id}</td>.*?</tr>', html, re.S
    )
    assert match, f"Zeile {task_id} fehlt"
    return match.group(0)


def test_due_today_is_red_with_text_heute_ak_14_1():
    html = row(Browser(CR03_TASKS).get("/").body, 5)
    assert html.startswith('<tr class="dringend">')
    assert '<span class="relativ">heute</span>' in html


@pytest.mark.parametrize(("task_id", "relative"), [(7, "morgen"), (3, "in 3 Tagen")])
def test_due_soon_is_yellow_ak_14_2(task_id, relative):
    html = row(Browser(CR03_TASKS).get("/").body, task_id)
    assert html.startswith('<tr class="bald">')
    assert f'<span class="relativ">{relative}</span>' in html


def test_later_due_is_not_colored_ak_14_3():
    html = row(Browser(CR03_TASKS).get("/").body, 4)
    assert html.startswith("<tr>")
    assert '<span class="relativ">in 4 Tagen</span>' in html


def test_overdue_is_red_with_mark_and_days_ak_14_4():
    html = row(Browser(CR03_TASKS).get("/").body, 1)
    assert html.startswith('<tr class="dringend">')
    assert '<span class="relativ">seit 5 Tagen</span>' in html
    assert "ÜBERFÄLLIG" in html


def test_one_day_overdue_uses_singular():
    html = row(Browser([Task(1, "A", due=date(2026, 12, 9))]).get("/").body, 1)
    assert '<span class="relativ">seit 1 Tag</span>' in html


def test_done_task_has_green_check_and_no_warning_ak_14_5():
    html = row(Browser(CR03_TASKS).get("/").body, 2)
    assert html.startswith('<tr class="erledigt">')
    assert '<span class="haken" role="img" aria-label="erledigt">✓</span>' in html
    assert "relativ" not in html
    assert "ÜBERFÄLLIG" not in html


def test_open_task_has_no_check():
    assert "haken" not in row(Browser(CR03_TASKS).get("/").body, 6)


def test_overview_counts_ignore_filter_ak_14_6():
    page = text(Browser(CR03_TASKS).get("/?status=erledigt").body)
    assert "6 Offen 2 Fällig 2 Bald fällig 1 / 7 Erledigt" in page
    assert '<progress class="fortschritt" value="1" max="7"' in Browser(CR03_TASKS).get("/").body


def test_overview_shows_long_date():
    assert "Donnerstag, 10. Dezember 2026" in Browser().get("/").body


def test_empty_list_has_no_progress_bar():
    assert "<progress" not in Browser().get("/").body


def test_reminder_lists_due_tasks_ak_15_1():
    body = Browser(CR03_TASKS).get("/").body
    assert "2 Aufgaben brauchen dich heute: 1 überfällig, 1 heute fällig." in text(body)
    assert re.findall(r'<a class="faellig-link" href="/aufgaben/(\d+)">', body) == ["1", "5"]


def test_reminder_singular():
    body = Browser([Task(1, "Mama anrufen", due=TODAY)]).get("/").body
    assert "1 Aufgabe braucht dich heute: 0 überfällig, 1 heute fällig." in text(body)


def test_no_reminder_without_due_tasks_ak_15_2():
    body = Browser([Task(1, "Später", due=date(2026, 12, 20))]).get("/").body
    assert 'class="erinnerung"' not in body


def test_reminder_escapes_title():
    body = Browser([Task(1, "<script>x</script>", due=TODAY)]).get("/").body
    assert "<script>x" not in body
    assert "&lt;script&gt;x&lt;/script&gt;" in body


def test_reminder_json_for_notifications_req_26():
    response = Browser(CR03_TASKS).get("/erinnerungen")
    assert response.status == 200
    assert response.content_type.startswith("application/json")
    assert response.headers["Cache-Control"] == "no-store"
    assert json.loads(response.body) == {
        "datum": "2026-12-10",
        "faellig": [
            {"id": 1, "titel": "Steuer abgeben", "art": "überfällig", "frist": "05.12.2026"},
            {"id": 5, "titel": "Mama anrufen", "art": "heute fällig", "frist": "10.12.2026"},
        ],
    }


def test_reminder_json_without_due_tasks():
    assert json.loads(Browser().get("/erinnerungen").body)["faellig"] == []


def test_every_page_loads_reminder_script_but_works_without_it_ak_15_5():
    browser = Browser([Task(1, "A")])
    for target in ("/", "/aufgaben/1", "/aufgaben/1/bearbeiten"):
        assert '<script src="/static/erinnerung.js" defer></script>' in browser.get(target).body
    # Kein eingebetteter Code: alles läuft über Formulare und Links
    assert "onclick" not in browser.get("/").body


def test_activate_button_is_hidden_until_script_runs():
    body = Browser().get("/").body
    assert 'id="erinnerung-aktivieren" hidden' in body
    # Sonst würde „display: inline-flex“ von .knopf das Attribut hidden aufheben
    assert "[hidden] { display: none !important; }" in Browser().get("/static/style.css").body


def test_reminder_script_is_served():
    response = Browser().get("/static/erinnerung.js")
    assert response.status == 200
    assert response.content_type.startswith("text/javascript")
    assert 'fetch("/erinnerungen"' in response.body
    assert "localStorage" in response.body


def test_other_static_files_are_not_served():
    assert Browser().get("/static/geheim.txt").status == 404


# --- Sonstiges ----------------------------------------------------------------------------


def test_success_message_only_from_fixed_texts():
    body = Browser().get("/?erfolg=<b>gehackt</b>&id=1").body
    assert "gehackt" not in body


def test_stylesheet_is_served():
    response = Browser().get("/static/style.css")
    assert response.status == 200
    assert response.content_type.startswith("text/css")
    assert ".karte" in response.body


def test_done_task_strikes_through_only_title_not_buttons():
    """#43: Bearbeiten und Löschen sollen bei erledigten Aufgaben nicht durchgestrichen sein."""
    browser = Browser([Task(1, "Fertig", status=Status.DONE)])
    body = browser.get("/").body
    assert '<tr class="erledigt">' in body
    assert '<a href="/aufgaben/1">Fertig</a>' in body  # nur der Titel-Link wird durchgestrichen
    css = browser.get("/static/style.css").body
    strike_rules = [line for line in css.splitlines() if "line-through" in line]
    assert strike_rules == [
        ".tabelle tr.erledigt td.titel a { color: var(--text-leise); "
        "text-decoration: line-through; }"
    ]


@pytest.mark.parametrize("target", ["/unbekannt", "/aufgaben/abc", "/aufgaben/1/x"])
def test_unknown_page_returns_404(target):
    assert Browser().get(target).status == 404


def test_wrong_method_returns_405():
    response = Browser().get("/aufgaben")
    assert response.status == 405
    assert response.headers["Allow"] == "POST"


def test_damaged_data_file_shows_error_page():
    class BrokenRepository(InMemoryTaskRepository):
        def load(self):
            raise StorageError("tasks.json", "Datendatei tasks.json ist beschädigt.")

    web = WebInterface(TaskService(BrokenRepository(), FixedClock(TODAY)))
    response = web.handle("GET", "/")
    assert response.status == 500
    assert "Datendatei tasks.json ist beschädigt." in response.body


# --- parse_due ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("text_in", "expected"),
    [
        ("2026-12-18", date(2026, 12, 18)),
        ("18.12.2026", date(2026, 12, 18)),
        (" 2028-02-29 ", date(2028, 2, 29)),
        ("", None),
        ("  ", None),
    ],
)
def test_parse_due_accepts_iso_and_german_format(text_in, expected):
    assert parse_due(text_in) == expected


@pytest.mark.parametrize("text_in", ["2026-02-30", "31.02.2026", "morgen", "1.2.2027"])
def test_parse_due_rejects_invalid_dates_req_12(text_in):
    with pytest.raises(Exception, match="Ungültige Frist"):
        parse_due(text_in)
