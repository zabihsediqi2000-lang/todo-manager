"""Tests für die Anwendungslogik (service.py).

Statt Datei und Systemuhr bekommt der ``TaskService`` die Attrappen
``InMemoryTaskRepository`` und ``FixedClock`` (Dependency Injection, ADR-004).

Teststufe: Unit-Test (Testkonzept 1.2).

Entstanden am 08.12.2026 (#22, v0.3); erweitert um Übersicht (CR-03) und Mail (CR-04).
"""

import ast
from datetime import date
from pathlib import Path

import pytest

from doubles import FakeMailer, FixedClock, InMemoryTaskRepository
from todo_manager import service as service_module
from todo_manager.model import (
    MAX_DESCRIPTION_LENGTH,
    MAX_TITLE_LENGTH,
    MailError,
    Priority,
    SortKey,
    Status,
    Task,
    TaskInfo,
    TaskNotFoundError,
    Urgency,
    ValidationError,
)
from todo_manager.service import TaskService

TODAY = date(2026, 12, 10)  # wie in AK-10.1 und sd 2.2


def make_service(tasks: list[Task] | None = None, next_id: int | None = None):
    repository = InMemoryTaskRepository(tasks, next_id)
    return TaskService(repository, FixedClock(TODAY)), repository


# --- Aufgabe anlegen (UC-01) --------------------------------------------------------------


def test_create_task_uses_defaults_req_05():
    service, repository = make_service()
    task = service.create_task("Einkaufen")
    assert task == Task(1, "Einkaufen", "", Priority.MEDIUM, None, Status.OPEN)
    assert repository.load().all() == [task]


def test_create_task_stores_all_given_fields_req_01():
    service, repository = make_service()
    task = service.create_task(
        "Steuer abgeben", "Belege im Ordner", Priority.HIGH, date(2027, 7, 31)
    )
    assert task == Task(
        1, "Steuer abgeben", "Belege im Ordner", Priority.HIGH, date(2027, 7, 31), Status.OPEN
    )
    assert repository.load().get(1) == task


def test_create_task_strips_title_req_02():
    service, _ = make_service()
    assert service.create_task("  Einkaufen  ").title == "Einkaufen"


@pytest.mark.parametrize("title", ["", "   ", "x" * (MAX_TITLE_LENGTH + 1)])
def test_create_task_rejects_invalid_title_and_saves_nothing_req_02(title):
    service, repository = make_service()
    with pytest.raises(ValidationError):
        service.create_task(title)
    assert repository.save_count == 0
    assert repository.load().next_id() == 1


def test_create_task_accepts_title_with_maximum_length_req_02():
    service, _ = make_service()
    assert len(service.create_task("x" * MAX_TITLE_LENGTH).title) == MAX_TITLE_LENGTH


def test_create_task_rejects_too_long_description_and_saves_nothing_req_06():
    service, repository = make_service()
    with pytest.raises(ValidationError, match=str(MAX_DESCRIPTION_LENGTH)):
        service.create_task("Einkaufen", "x" * (MAX_DESCRIPTION_LENGTH + 1))
    assert repository.save_count == 0


def test_create_task_issues_increasing_ids_req_03():
    service, _ = make_service()
    assert [service.create_task(t).id for t in ("A", "B", "C")] == [1, 2, 3]


def test_create_task_never_reuses_id_of_deleted_task_req_03():
    service, _ = make_service()
    service.create_task("A")
    service.create_task("B")
    service.delete_task(2)
    assert service.create_task("C").id == 3


def test_create_task_continues_after_stored_next_id_req_03():
    service, _ = make_service([Task(1, "A")], next_id=5)
    assert service.create_task("B").id == 5


def test_create_task_saves_immediately_req_19():
    service, repository = make_service()
    service.create_task("Einkaufen")
    assert repository.save_count == 1


# --- Aufgabe abfragen (REQ-08, REQ-09, REQ-21) -------------------------------------------


def test_get_task_returns_stored_task():
    task = Task(1, "Einkaufen")
    service, _ = make_service([task])
    assert service.get_task(1) == task


def test_get_task_with_unknown_id_raises_req_08():
    service, _ = make_service([Task(1, "Einkaufen")])
    with pytest.raises(TaskNotFoundError, match="Aufgabe mit ID 7 nicht gefunden."):
        service.get_task(7)


def test_get_task_info_marks_overdue_task_req_21():
    task = Task(1, "Einkaufen", due=date(2026, 12, 9))
    service, _ = make_service([task])
    info = service.get_task_info(1)
    assert info.task == task
    assert info.is_overdue is True


def test_get_task_info_with_unknown_id_raises_req_08():
    service, _ = make_service()
    with pytest.raises(TaskNotFoundError):
        service.get_task_info(1)


# --- Aufgabe bearbeiten (UC-02) -----------------------------------------------------------

ORIGINAL = Task(1, "Steuer abgeben", "Belege", Priority.HIGH, date(2027, 7, 31), Status.IN_PROGRESS)


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        ({"title": "Steuer senden"}, {"title": "Steuer senden"}),
        ({"description": "Neu"}, {"description": "Neu"}),
        ({"description": ""}, {"description": ""}),
        ({"priority": Priority.LOW}, {"priority": Priority.LOW}),
        ({"due": date(2027, 8, 1)}, {"due": date(2027, 8, 1)}),
        ({"clear_due": True}, {"due": None}),
    ],
)
def test_update_task_changes_only_given_field_req_07(changes, expected):
    service, repository = make_service([ORIGINAL])
    updated = service.update_task(1, **changes)
    want = Task(**{**ORIGINAL.__dict__, **expected})
    assert updated == want
    assert repository.load().get(1) == want
    assert repository.save_count == 1


def test_update_task_without_changes_keeps_task():
    service, _ = make_service([ORIGINAL])
    assert service.update_task(1) == ORIGINAL


def test_update_task_strips_new_title_req_02():
    service, _ = make_service([ORIGINAL])
    assert service.update_task(1, title="  Neu  ").title == "Neu"


@pytest.mark.parametrize(
    "changes",
    [{"title": "   "}, {"description": "x" * (MAX_DESCRIPTION_LENGTH + 1)}],
)
def test_update_task_rejects_invalid_values_and_saves_nothing_req_02_req_06(changes):
    service, repository = make_service([ORIGINAL])
    with pytest.raises(ValidationError):
        service.update_task(1, **changes)
    assert repository.save_count == 0
    assert repository.load().get(1) == ORIGINAL


def test_update_task_with_unknown_id_changes_nothing_req_08():
    service, repository = make_service([ORIGINAL])
    with pytest.raises(TaskNotFoundError):
        service.update_task(2, title="Neu")
    assert repository.save_count == 0


def test_update_task_rejects_due_together_with_clear_due():
    service, repository = make_service([ORIGINAL])
    with pytest.raises(ValueError, match="schließen sich aus"):
        service.update_task(1, due=date(2027, 1, 1), clear_due=True)
    assert repository.save_count == 0


# --- Status ändern (UC-04) ----------------------------------------------------------------


@pytest.mark.parametrize("old", list(Status))
@pytest.mark.parametrize("new", list(Status))
def test_change_status_allows_every_transition_req_13(old, new):
    service, repository = make_service([Task(1, "Einkaufen", status=old)])
    assert service.change_status(1, new).status is new
    assert repository.load().get(1).status is new
    assert repository.save_count == 1


def test_change_status_keeps_other_fields_req_13():
    service, _ = make_service([ORIGINAL])
    updated = service.change_status(1, Status.DONE)
    assert updated == Task(**{**ORIGINAL.__dict__, "status": Status.DONE})


def test_change_status_with_unknown_id_changes_nothing_req_08():
    service, repository = make_service()
    with pytest.raises(TaskNotFoundError):
        service.change_status(1, Status.DONE)
    assert repository.save_count == 0


# --- Aufgabe löschen (UC-03) --------------------------------------------------------------


def test_delete_task_removes_task_and_saves_req_09_req_19():
    service, repository = make_service([Task(1, "A"), Task(2, "B")])
    service.delete_task(1)
    assert [t.id for t in repository.load().all()] == [2]
    assert repository.save_count == 1


def test_delete_task_with_unknown_id_changes_nothing_req_08():
    service, repository = make_service([Task(1, "A")])
    with pytest.raises(TaskNotFoundError):
        service.delete_task(2)
    assert repository.save_count == 0
    assert len(repository.load().all()) == 1


# --- Aufgaben anzeigen, filtern, sortieren (UC-05, UC-07, UC-08) -------------------------

LIST_TASKS = [
    Task(1, "A", priority=Priority.LOW, due=date(2026, 12, 20), status=Status.OPEN),
    Task(2, "B", priority=Priority.HIGH, due=None, status=Status.DONE),
    Task(3, "C", priority=Priority.HIGH, due=date(2026, 12, 5), status=Status.OPEN),
    Task(4, "D", priority=Priority.MEDIUM, due=date(2026, 12, 5), status=Status.IN_PROGRESS),
    Task(5, "E", priority=Priority.HIGH, due=None, status=Status.OPEN),
]


def ids(infos: list[TaskInfo]) -> list[int]:
    return [info.task.id for info in infos]


def test_list_tasks_without_tasks_is_empty_req_15():
    service, _ = make_service()
    assert service.list_tasks() == []


def test_list_tasks_without_options_sorts_by_id_req_14():
    service, _ = make_service(list(reversed(LIST_TASKS)))
    assert ids(service.list_tasks()) == [1, 2, 3, 4, 5]


def test_list_tasks_filters_by_status_req_16():
    service, _ = make_service(LIST_TASKS)
    assert ids(service.list_tasks(status=Status.OPEN)) == [1, 3, 5]


def test_list_tasks_filters_by_priority_req_16():
    service, _ = make_service(LIST_TASKS)
    assert ids(service.list_tasks(priority=Priority.HIGH)) == [2, 3, 5]


def test_list_tasks_combines_filters_with_and_req_16():
    service, _ = make_service(LIST_TASKS)
    assert ids(service.list_tasks(status=Status.OPEN, priority=Priority.HIGH)) == [3, 5]


def test_list_tasks_with_filter_without_match_is_empty_req_16():
    service, _ = make_service(LIST_TASKS)
    assert service.list_tasks(status=Status.DONE, priority=Priority.LOW) == []


def test_list_tasks_sorts_by_due_without_due_last_then_id_req_17():
    service, _ = make_service(LIST_TASKS)
    assert ids(service.list_tasks(sort_by=SortKey.DUE)) == [3, 4, 1, 2, 5]


def test_list_tasks_sorts_by_priority_then_id_req_17():
    service, _ = make_service(LIST_TASKS)
    assert ids(service.list_tasks(sort_by=SortKey.PRIORITY)) == [2, 3, 5, 4, 1]


def test_list_tasks_filters_first_then_sorts_req_17():
    service, _ = make_service(LIST_TASKS)
    result = service.list_tasks(status=Status.OPEN, sort_by=SortKey.DUE)
    assert ids(result) == [3, 1, 5]


def test_list_tasks_marks_overdue_tasks_req_18():
    service, _ = make_service(LIST_TASKS)
    overdue = {info.task.id: info.is_overdue for info in service.list_tasks()}
    # 3 und 4: Frist vor dem 10.12.2026, nicht erledigt; 1: Frist in der Zukunft;
    # 2 und 5: keine Frist
    assert overdue == {1: False, 2: False, 3: True, 4: True, 5: False}


def test_list_tasks_due_today_is_not_overdue_req_18():
    service, _ = make_service([Task(1, "A", due=TODAY)])
    assert service.list_tasks()[0].is_overdue is False


def test_list_tasks_done_task_with_past_due_is_not_overdue_req_18():
    service, _ = make_service([Task(1, "A", due=date(2026, 1, 1), status=Status.DONE)])
    assert service.list_tasks()[0].is_overdue is False


def test_list_tasks_does_not_save():
    service, repository = make_service(LIST_TASKS)
    service.list_tasks(status=Status.OPEN, sort_by=SortKey.PRIORITY)
    assert repository.save_count == 0


def test_list_tasks_adds_urgency_and_days_req_23():
    service, _ = make_service([Task(1, "Mama anrufen", due=TODAY), Task(2, "Ohne Frist")])
    first, second = service.list_tasks()
    assert (first.urgency, first.days_until_due) == (Urgency.DUE_TODAY, 0)
    assert (second.urgency, second.days_until_due) == (Urgency.NONE, None)


# --- Kennzahlen und Erinnerung (CR-03, UC-10) -----------------------------------------------

# Beispiel aus AK-14.6: 7 Aufgaben, heute ist der 10.12.2026
OVERVIEW_TASKS = [
    Task(1, "Steuer abgeben", due=date(2026, 12, 5)),  # überfällig
    Task(2, "Zimmer aufräumen", due=date(2026, 12, 1), status=Status.DONE),  # erledigt
    Task(3, "Einkaufen", due=date(2026, 12, 12)),  # bald fällig
    Task(4, "Hausarbeit", due=date(2026, 12, 18)),  # später
    Task(5, "Mama anrufen", due=TODAY, status=Status.IN_PROGRESS),  # heute fällig
    Task(6, "Lesen"),  # ohne Frist
    Task(7, "Bewerbung", due=date(2026, 12, 11)),  # bald fällig
]


def test_overview_counts_all_tasks_ak_14_6():
    overview = make_service(OVERVIEW_TASKS)[0].get_overview()
    assert overview.today == TODAY
    assert (overview.total, overview.done, overview.open) == (7, 1, 6)
    assert (overview.overdue, overview.due_today, overview.due) == (1, 1, 2)
    assert overview.due_soon == 2


def test_overview_lists_due_tasks_oldest_first_ak_15_1():
    overview = make_service(OVERVIEW_TASKS)[0].get_overview()
    assert [info.task.id for info in overview.due_tasks] == [1, 5]
    assert [info.urgency for info in overview.due_tasks] == [Urgency.OVERDUE, Urgency.DUE_TODAY]


def test_overview_without_due_tasks_ak_15_2():
    overview = make_service([Task(1, "Später", due=date(2026, 12, 20))])[0].get_overview()
    assert overview.due == 0
    assert overview.due_tasks == ()


def test_overview_of_empty_list():
    overview = make_service()[0].get_overview()
    assert (overview.total, overview.done, overview.due, overview.due_soon) == (0, 0, 0, 0)


def test_overview_does_not_save():
    service, repository = make_service(OVERVIEW_TASKS)
    service.get_overview()
    assert repository.save_count == 0


# --- Erinnerung per E-Mail (CR-04, REQ-27) ------------------------------------------------


def test_send_reminder_mails_due_tasks_ak_16_1():
    service, repository = make_service(OVERVIEW_TASKS)
    mailer = FakeMailer()
    overview = service.send_reminder(mailer)
    assert overview.due == 2
    assert mailer.sent == [
        (
            "To-do-Manager: 2 Aufgaben fällig (10.12.2026)",
            "Hallo,\n\nam 10.12.2026 brauchen dich diese Aufgaben:\n\n"
            "- Steuer abgeben – überfällig (Frist 05.12.2026)\n"
            "- Mama anrufen – heute fällig (Frist 10.12.2026)\n\n"
            "Diese E-Mail hat der To-do-Manager mit „todo erinnern --mail“ gesendet.\n",
        )
    ]
    assert repository.save_count == 0


def test_send_reminder_singular_subject():
    service, _ = make_service([Task(1, "Mama anrufen", due=TODAY)])
    mailer = FakeMailer()
    service.send_reminder(mailer)
    assert mailer.sent[0][0] == "To-do-Manager: 1 Aufgabe fällig (10.12.2026)"


def test_send_reminder_without_due_tasks_sends_nothing_ak_16_2():
    service, _ = make_service([Task(1, "Später", due=date(2026, 12, 12))])
    mailer = FakeMailer()
    assert service.send_reminder(mailer).due == 0
    assert mailer.sent == []


def test_reminder_mail_contains_no_description_nfr_05():
    task = Task(1, "Arzt", "Diagnose: privat", due=TODAY)
    service, _ = make_service([task])
    mailer = FakeMailer()
    service.send_reminder(mailer)
    assert "Diagnose" not in mailer.sent[0][1]


def test_send_reminder_passes_mail_error_on():
    service, _ = make_service([Task(1, "A", due=TODAY)])
    with pytest.raises(MailError):
        service.send_reminder(FakeMailer(error=MailError("kaputt")))


# --- Architekturregel (Detailentwurf 1.4) -------------------------------------------------


def test_service_does_not_import_data_access_modules():
    """Abhängigkeitsumkehr: service.py kennt Repository und Uhr nur als Schnittstelle."""
    tree = ast.parse(Path(service_module.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imported.add(node.module)
        elif isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
    assert "todo_manager.repository" not in imported
    assert "todo_manager.clock" not in imported
