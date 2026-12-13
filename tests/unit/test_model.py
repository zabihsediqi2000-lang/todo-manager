"""Unit-Tests für das Domänenmodell (src/todo_manager/model.py).

Geprüft werden die Regeln, die überall gelten: Prüfregeln von ``Task`` (Titel, Länge,
ID), Datumseingabe TT.MM.JJJJ, Dringlichkeit (überfällig, heute, bald fällig) und die
ID-Vergabe von ``TaskCollection`` (REQ-03). Keine Datei, keine Uhr: Das Datum wird
jedem Test direkt übergeben.

Teststufe: Unit-Test (Testkonzept 1.2).

Entstanden am 08.12.2026 (#15, im Review #20 neu gegliedert, v0.3).
"""

import dataclasses
from datetime import date
from pathlib import Path

import pytest

from todo_manager.model import (
    DUE_SOON_DAYS,
    MAX_DESCRIPTION_LENGTH,
    MAX_TITLE_LENGTH,
    Priority,
    SortKey,
    Status,
    StorageError,
    Task,
    TaskCollection,
    TaskInfo,
    TaskNotFoundError,
    TaskOverview,
    TodoError,
    Urgency,
    ValidationError,
    format_date,
    parse_date,
)

TODAY = date(2026, 12, 8)


# --- Priority ------------------------------------------------------------------


def test_priority_values_follow_glossary():
    assert [p.value for p in Priority] == ["hoch", "mittel", "niedrig"]


def test_priority_rank_orders_high_first():
    assert Priority.HIGH.rank() < Priority.MEDIUM.rank() < Priority.LOW.rank()


@pytest.mark.parametrize("text", ["hoch", "HOCH", "Hoch", "  hoch "])
def test_priority_from_text_ignores_case_ak_04_3(text):
    assert Priority.from_text(text) is Priority.HIGH


def test_priority_from_text_rejects_unknown_value_and_names_allowed_ak_04_2():
    with pytest.raises(ValidationError) as error:
        Priority.from_text("dringend")
    assert error.value.message == "Ungültige Priorität „dringend“. Erlaubt: hoch, mittel, niedrig."


# --- Status --------------------------------------------------------------------


def test_status_values_follow_glossary():
    assert [s.value for s in Status] == ["offen", "in Bearbeitung", "erledigt"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [("offen", Status.OPEN), ("IN BEARBEITUNG", Status.IN_PROGRESS), ("Erledigt", Status.DONE)],
)
def test_status_from_text_ignores_case(text, expected):
    assert Status.from_text(text) is expected


def test_status_from_text_rejects_unknown_value_and_names_allowed_ak_06_2():
    with pytest.raises(ValidationError) as error:
        Status.from_text("fertig")
    assert "offen, in Bearbeitung, erledigt" in error.value.message


def test_sort_key_values_match_cli_options():
    assert [k.value for k in SortKey] == ["frist", "prioritaet"]


# --- Task: Standardwerte und Invarianten -----------------------------------------


def test_new_task_defaults_to_medium_priority_open_status_and_no_due_ak_01_1():
    task = Task(1, "Hausarbeit abgeben")
    assert task.priority is Priority.MEDIUM
    assert task.status is Status.OPEN
    assert task.due is None
    assert task.description == ""


def test_task_is_immutable():
    task = Task(1, "Einkaufen")
    with pytest.raises(dataclasses.FrozenInstanceError):
        task.title = "Anders"  # type: ignore[misc]


@pytest.mark.parametrize("task_id", [0, -1])
def test_task_rejects_id_below_one(task_id):
    with pytest.raises(ValidationError):
        Task(task_id, "Einkaufen")


@pytest.mark.parametrize("title", ["", "   "])
def test_task_rejects_empty_title_ak_01_2(title):
    with pytest.raises(ValidationError, match="nicht leer"):
        Task(1, title)


@pytest.mark.parametrize("title", [" Einkaufen", "Einkaufen ", "  Einkaufen "])
def test_task_rejects_title_with_surrounding_spaces(title):
    with pytest.raises(ValidationError, match="Leerzeichen"):
        Task(1, title)


def test_task_accepts_title_with_maximum_length():
    assert len(Task(1, "x" * MAX_TITLE_LENGTH).title) == 100


def test_task_rejects_title_longer_than_maximum():
    with pytest.raises(ValidationError, match="höchstens 100 Zeichen"):
        Task(1, "x" * (MAX_TITLE_LENGTH + 1))


def test_task_accepts_description_with_maximum_length():
    assert len(Task(1, "Titel", "x" * MAX_DESCRIPTION_LENGTH).description) == 500


def test_task_rejects_description_longer_than_maximum_and_names_limit_ak_01_5():
    with pytest.raises(ValidationError, match="höchstens 500 Zeichen"):
        Task(1, "Titel", "x" * (MAX_DESCRIPTION_LENGTH + 1))


def test_replace_checks_invariants_again():
    task = Task(1, "Einkaufen")
    with pytest.raises(ValidationError):
        dataclasses.replace(task, title="")


# --- Task.is_overdue (Glossar „Überfällig“, REQ-18) -------------------------------


@pytest.mark.parametrize(
    ("due", "status", "expected"),
    [
        (date(2026, 12, 7), Status.OPEN, True),  # Frist gestern
        (date(2026, 12, 7), Status.IN_PROGRESS, True),
        (date(2026, 12, 7), Status.DONE, False),  # erledigt ist nie überfällig
        (TODAY, Status.OPEN, False),  # Frist heute ist noch nicht überfällig
        (date(2026, 12, 9), Status.OPEN, False),
        (None, Status.OPEN, False),  # ohne Frist nie überfällig
    ],
)
def test_is_overdue(due, status, expected):
    task = Task(1, "Steuer abgeben", due=due, status=status)
    assert task.is_overdue(TODAY) is expected


def test_task_info_of_calculates_values_for_the_day():
    task = Task(1, "Einkaufen", due=date(2026, 12, 6))
    info = TaskInfo.of(task, TODAY)
    assert info.task is task
    assert info.is_overdue is True
    assert info.urgency is Urgency.OVERDUE
    assert info.days_until_due == -2


# --- Dringlichkeit (Glossar „heute fällig“, „bald fällig“, „fällig“; CR-03) ----------------


@pytest.mark.parametrize(
    ("due", "expected"),
    [
        (date(2026, 12, 3), Urgency.OVERDUE),  # AK-14.4
        (date(2026, 12, 7), Urgency.OVERDUE),
        (date(2026, 12, 8), Urgency.DUE_TODAY),  # AK-14.1
        (date(2026, 12, 9), Urgency.DUE_SOON),  # AK-14.2 „morgen“
        (date(2026, 12, 11), Urgency.DUE_SOON),  # 3 Tage: letzter Tag „bald fällig“
        (date(2026, 12, 12), Urgency.NONE),  # AK-14.3: 4 Tage
        (None, Urgency.NONE),
    ],
)
def test_urgency_follows_glossary(due, expected):
    assert Task(1, "Aufgabe", due=due).urgency(TODAY) is expected


@pytest.mark.parametrize("status", [Status.OPEN, Status.IN_PROGRESS])
def test_urgency_ignores_status_open_or_in_progress(status):
    assert Task(1, "A", due=TODAY, status=status).urgency(TODAY) is Urgency.DUE_TODAY


@pytest.mark.parametrize("due", [date(2026, 12, 1), TODAY, date(2026, 12, 9)])
def test_done_task_is_never_urgent_ak_14_5(due):
    assert Task(1, "A", due=due, status=Status.DONE).urgency(TODAY) is Urgency.NONE


def test_due_soon_limit_is_three_days():
    assert DUE_SOON_DAYS == 3


@pytest.mark.parametrize(
    ("urgency", "expected"),
    [
        (Urgency.OVERDUE, True),
        (Urgency.DUE_TODAY, True),
        (Urgency.DUE_SOON, False),
        (Urgency.NONE, False),
    ],
)
def test_only_overdue_and_due_today_count_as_due(urgency, expected):
    assert urgency.is_due is expected


@pytest.mark.parametrize(
    ("due", "expected"),
    [(date(2026, 12, 3), -5), (TODAY, 0), (date(2026, 12, 10), 2), (None, None)],
)
def test_days_until_due(due, expected):
    assert Task(1, "A", due=due).days_until_due(TODAY) == expected


def test_overview_counts_open_and_due():
    overview = TaskOverview(
        today=TODAY, total=7, done=1, overdue=1, due_today=1, due_soon=2, due_tasks=()
    )
    assert overview.open == 6
    assert overview.due == 2


# --- TaskCollection ---------------------------------------------------------------


def test_empty_collection_starts_with_id_one():
    collection = TaskCollection()
    assert collection.all() == []
    assert collection.next_id() == 1


def test_issue_id_counts_up():
    collection = TaskCollection()
    assert [collection.issue_id(), collection.issue_id()] == [1, 2]
    assert collection.next_id() == 3


def test_add_and_get():
    collection = TaskCollection()
    task = Task(collection.issue_id(), "Einkaufen")
    collection.add(task)
    assert collection.get(1) is task


def test_id_is_never_reused_after_delete_ak_01_6():
    collection = TaskCollection()
    for title in ["Erste", "Zweite"]:
        collection.add(Task(collection.issue_id(), title))
    collection.remove(2)
    assert collection.issue_id() == 3


def test_all_returns_tasks_sorted_by_id():
    collection = TaskCollection([Task(3, "C"), Task(1, "A"), Task(2, "B")], next_id=4)
    assert [task.id for task in collection.all()] == [1, 2, 3]


def test_replace_swaps_task_with_same_id():
    collection = TaskCollection([Task(1, "Alt")], next_id=2)
    collection.replace(Task(1, "Neu"))
    assert collection.get(1).title == "Neu"


@pytest.mark.parametrize(
    "action",
    [
        lambda c: c.get(7),
        lambda c: c.replace(Task(7, "Gibt es nicht")),
        lambda c: c.remove(7),
    ],
)
def test_unknown_id_raises_task_not_found_req_08(action):
    collection = TaskCollection([Task(1, "Einkaufen")], next_id=2)
    with pytest.raises(TaskNotFoundError) as error:
        action(collection)
    assert error.value.task_id == 7
    assert error.value.message == "Aufgabe mit ID 7 nicht gefunden."


def test_add_rejects_duplicate_id():
    collection = TaskCollection([Task(1, "Einkaufen")], next_id=2)
    with pytest.raises(ValueError):
        collection.add(Task(1, "Doppelt"))


def test_add_rejects_id_not_issued():
    collection = TaskCollection()
    with pytest.raises(ValueError):
        collection.add(Task(5, "Selbst ausgedacht"))


def test_constructor_rejects_duplicate_ids():
    with pytest.raises(ValueError):
        TaskCollection([Task(1, "A"), Task(1, "B")], next_id=2)


@pytest.mark.parametrize("next_id", [0, 1, 2])
def test_constructor_rejects_next_id_not_above_existing_ids(next_id):
    with pytest.raises(ValueError):
        TaskCollection([Task(2, "A")], next_id=next_id)


# --- Ausnahmen ----------------------------------------------------------------------


def test_all_domain_errors_are_todo_errors():
    for error in [
        ValidationError("x"),
        TaskNotFoundError(1),
        StorageError(Path("tasks.json"), "x"),
    ]:
        assert isinstance(error, TodoError)


def test_storage_error_keeps_path():
    error = StorageError(Path("tasks.json"), "Datei beschädigt.")
    assert error.path == Path("tasks.json")
    assert str(error) == "Datei beschädigt."


# --- Datum (Glossar „Frist“, REQ-11, REQ-12) -----------------------------------------------


def test_format_date_uses_german_format():
    assert format_date(date(2026, 12, 5)) == "05.12.2026"


@pytest.mark.parametrize(
    ("text_in", "expected"),
    [("18.12.2026", date(2026, 12, 18)), (" 29.02.2028 ", date(2028, 2, 29))],
)
def test_parse_date_accepts_german_format(text_in, expected):
    assert parse_date(text_in) == expected


@pytest.mark.parametrize("text_in", ["31.02.2026", "2026-12-18", "1.2.2027", "morgen", ""])
def test_parse_date_rejects_other_input_with_example_req_12(text_in):
    with pytest.raises(
        ValidationError, match=r"Ungültige Frist .*TT\.MM\.JJJJ, z\. B\. 31\.07\.2027"
    ):
        parse_date(text_in)
