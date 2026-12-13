"""Tests für die Kommandozeile (cli.py).

Die CLI bekommt einen echten ``TaskService`` mit den Attrappen ``InMemoryTaskRepository``
und ``FixedClock`` sowie ``StringIO`` statt Terminal. Die Tests folgen den
Akzeptanzkriterien (AK-…) aus ``docs/requirements/03-epics-und-user-stories.md``.

Teststufe: Unit-Test (Testkonzept 1.2). Testnamen mit ``ak_…`` gehören zu einem
Akzeptanzkriterium und stehen in ``docs/testing/02-akzeptanztests.md``.

Entstanden am 08.12.2026 (#24, v0.3), mit jeder neuen Funktion erweitert.
"""

from datetime import date
from io import StringIO

import pytest

from doubles import FakeMailer, FixedClock, InMemoryTaskRepository
from todo_manager.cli import CommandLineInterface
from todo_manager.model import MailError, Priority, Status, Task
from todo_manager.service import TaskService

TODAY = date(2026, 12, 10)


class Terminal:
    """Startet Befehle und merkt sich Ausgaben und die Fragen der Löschbestätigung."""

    def __init__(
        self,
        tasks: list[Task] | None = None,
        answers: list[str] | None = None,
        mailer_factory=None,
    ):
        self.repository = InMemoryTaskRepository(tasks)
        self.answers = list(answers or [])
        self.prompts: list[str] = []
        self.out = StringIO()
        self.err = StringIO()
        self.cli = CommandLineInterface(
            TaskService(self.repository, FixedClock(TODAY)),
            self._input,
            self.out,
            self.err,
            mailer_factory,
        )

    def _input(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self.answers:
            raise EOFError
        return self.answers.pop(0)

    def run(self, *argv: str) -> int:
        self.out.seek(0)
        self.out.truncate()
        self.err.seek(0)
        self.err.truncate()
        return self.cli.run(list(argv))

    @property
    def stdout(self) -> str:
        return self.out.getvalue()

    @property
    def stderr(self) -> str:
        return self.err.getvalue()

    def stored(self, task_id: int) -> Task:
        return self.repository.load().get(task_id)

    def stored_ids(self) -> list[int]:
        return [task.id for task in self.repository.load().all()]


# --- neu (UC-01) -------------------------------------------------------------------------


def test_new_creates_task_with_defaults_and_prints_id_ak_01_1():
    terminal = Terminal()
    assert terminal.run("neu", "Hausarbeit abgeben") == 0
    assert terminal.stdout == "Aufgabe 1 angelegt.\n"
    assert terminal.stored(1) == Task(1, "Hausarbeit abgeben", "", Priority.MEDIUM, None)


@pytest.mark.parametrize("title", ["", "   "])
def test_new_with_empty_title_creates_nothing_ak_01_2(title):
    terminal = Terminal()
    assert terminal.run("neu", title) == 1
    assert "Titel darf nicht leer sein" in terminal.stderr
    assert terminal.stored_ids() == []


def test_new_with_priority_and_due_ak_01_3():
    terminal = Terminal()
    assert terminal.run("neu", "Einkaufen", "-p", "hoch", "-f", "18.12.2026") == 0
    task = terminal.stored(1)
    assert (task.priority, task.due) == (Priority.HIGH, date(2026, 12, 18))


def test_new_with_long_options_and_description():
    terminal = Terminal()
    args = ["--prioritaet", "niedrig", "--frist", "01.01.2027", "--beschreibung", "Text"]
    assert terminal.run("neu", "A", *args) == 0
    assert terminal.stored(1) == Task(1, "A", "Text", Priority.LOW, date(2027, 1, 1))


def test_new_strips_title_ak_01_4():
    terminal = Terminal()
    terminal.run("neu", "  Einkaufen ")
    assert terminal.stored(1).title == "Einkaufen"


def test_new_with_too_long_description_names_maximum_ak_01_5():
    terminal = Terminal()
    assert terminal.run("neu", "A", "-b", "x" * 501) == 1
    assert "500 Zeichen" in terminal.stderr
    assert terminal.stored_ids() == []


def test_new_after_deleting_last_task_gets_new_id_ak_01_6():
    terminal = Terminal([Task(1, "A"), Task(2, "B")], answers=["j"])
    terminal.run("loeschen", "2")
    terminal.run("neu", "C")
    assert terminal.stdout == "Aufgabe 3 angelegt.\n"


def test_new_with_unknown_priority_names_allowed_values_ak_04_2():
    terminal = Terminal()
    assert terminal.run("neu", "A", "-p", "dringend") == 1
    assert terminal.stderr == "Ungültige Priorität „dringend“. Erlaubt: hoch, mittel, niedrig.\n"
    assert terminal.stored_ids() == []


def test_new_accepts_priority_in_capitals_ak_04_3():
    terminal = Terminal()
    terminal.run("neu", "A", "-p", "HOCH")
    assert terminal.stored(1).priority is Priority.HIGH


@pytest.mark.parametrize("text", ["31.02.2026", "2026-12-18", "1.2.2027", "morgen", "18.12.26"])
def test_new_with_invalid_due_shows_format_and_example_ak_05_2(text):
    terminal = Terminal()
    assert terminal.run("neu", "A", "-f", text) == 1
    assert f"Ungültige Frist „{text}“" in terminal.stderr
    assert "TT.MM.JJJJ, z. B. 31.07.2027" in terminal.stderr
    assert terminal.stored_ids() == []


def test_new_accepts_leap_day():
    terminal = Terminal()
    assert terminal.run("neu", "A", "-f", "29.02.2028") == 0
    assert terminal.stored(1).due == date(2028, 2, 29)


# --- bearbeiten (UC-02) ----------------------------------------------------------------

ORIGINAL = Task(3, "Steuer", "Belege", Priority.MEDIUM, date(2027, 7, 31), Status.IN_PROGRESS)


def test_edit_title_keeps_other_fields_ak_02_1():
    terminal = Terminal([ORIGINAL])
    assert terminal.run("bearbeiten", "3", "-t", "Folien lesen") == 0
    assert terminal.stdout == "Aufgabe 3 geändert.\n"
    assert terminal.stored(3) == Task(
        3, "Folien lesen", "Belege", Priority.MEDIUM, date(2027, 7, 31), Status.IN_PROGRESS
    )


def test_edit_unknown_id_changes_nothing_ak_02_2():
    terminal = Terminal([ORIGINAL])
    assert terminal.run("bearbeiten", "99", "-t", "Neu") == 1
    assert terminal.stderr == "Aufgabe mit ID 99 nicht gefunden.\n"
    assert terminal.repository.save_count == 0


def test_edit_priority_ak_04_1():
    terminal = Terminal([ORIGINAL])
    terminal.run("bearbeiten", "3", "--prioritaet", "hoch")
    assert terminal.stored(3).priority is Priority.HIGH


def test_edit_sets_due_ak_05_1():
    terminal = Terminal([Task(3, "A")])
    terminal.run("bearbeiten", "3", "-f", "20.12.2026")
    assert terminal.stored(3).due == date(2026, 12, 20)


def test_edit_removes_due_ak_05_3():
    terminal = Terminal([ORIGINAL])
    assert terminal.run("bearbeiten", "3", "--keine-frist") == 0
    assert terminal.stored(3).due is None


def test_edit_description_can_be_emptied():
    terminal = Terminal([ORIGINAL])
    terminal.run("bearbeiten", "3", "-b", "")
    assert terminal.stored(3).description == ""


def test_edit_without_options_explains_usage():
    terminal = Terminal([ORIGINAL])
    assert terminal.run("bearbeiten", "3") == 1
    assert "Keine Änderung angegeben" in terminal.stderr
    assert terminal.repository.save_count == 0


def test_edit_rejects_due_together_with_no_due():
    terminal = Terminal([ORIGINAL])
    assert terminal.run("bearbeiten", "3", "-f", "01.01.2027", "--keine-frist") == 2
    assert terminal.repository.save_count == 0


# --- loeschen (UC-03) --------------------------------------------------------------------


def test_delete_after_confirmation_shows_title_and_deletes_ak_03_1():
    terminal = Terminal([Task(2, "Einkaufen")], answers=["j"])
    assert terminal.run("loeschen", "2") == 0
    assert terminal.prompts == ["Aufgabe 2 „Einkaufen“ wirklich löschen? (j/n) "]
    assert terminal.stdout == "Aufgabe 2 gelöscht.\n"
    assert terminal.stored_ids() == []


@pytest.mark.parametrize("answer", ["n", "ja", "J", "", "jj"])
def test_delete_with_other_answer_keeps_task_ak_03_2(answer):
    terminal = Terminal([Task(2, "Einkaufen")], answers=[answer])
    assert terminal.run("loeschen", "2") == 0
    assert terminal.stdout == "Löschen abgebrochen.\n"
    assert terminal.stored_ids() == [2]


@pytest.mark.parametrize("answer", [" j ", "j\r", "﻿j"])
def test_delete_ignores_whitespace_and_bom_around_j(answer):
    terminal = Terminal([Task(2, "Einkaufen")], answers=[answer])
    terminal.run("loeschen", "2")
    assert terminal.stored_ids() == []


def test_delete_without_input_aborts():
    terminal = Terminal([Task(2, "Einkaufen")])
    assert terminal.run("loeschen", "2") == 0
    assert terminal.stdout == "Löschen abgebrochen.\n"
    assert terminal.stored_ids() == [2]


def test_delete_aborted_with_ctrl_c_keeps_task():
    """Strg+C bei der Rückfrage bricht ab, ohne englische Fehlerausgabe (Review #74)."""
    terminal = Terminal([Task(2, "Einkaufen")])

    def press_ctrl_c(prompt):
        raise KeyboardInterrupt

    terminal.cli._input = press_ctrl_c
    assert terminal.run("loeschen", "2") == 0
    assert terminal.stdout == "\nLöschen abgebrochen.\n"
    assert terminal.stored_ids() == [2]


def test_delete_unknown_id_asks_nothing_req_08():
    terminal = Terminal([Task(2, "Einkaufen")], answers=["j"])
    assert terminal.run("loeschen", "7") == 1
    assert terminal.stderr == "Aufgabe mit ID 7 nicht gefunden.\n"
    assert terminal.prompts == []


# --- status (UC-04) ----------------------------------------------------------------------


def test_status_done_ak_06_1():
    terminal = Terminal([Task(1, "A")])
    assert terminal.run("status", "1", "erledigt") == 0
    assert terminal.stdout == "Status von Aufgabe 1: erledigt.\n"
    assert terminal.stored(1).status is Status.DONE


def test_status_unknown_value_names_allowed_values_ak_06_2():
    terminal = Terminal([Task(1, "A")])
    assert terminal.run("status", "1", "fertig") == 1
    assert terminal.stderr == (
        "Ungültiger Status „fertig“. Erlaubt: offen, in Bearbeitung, erledigt.\n"
    )
    assert terminal.repository.save_count == 0


def test_status_reopen_done_task_ak_06_3():
    terminal = Terminal([Task(1, "A", status=Status.DONE)])
    terminal.run("status", "1", "offen")
    assert terminal.stored(1).status is Status.OPEN


@pytest.mark.parametrize(
    "words", [["in Bearbeitung"], ["in", "bearbeitung"], ["IN", "BEARBEITUNG"]]
)
def test_status_in_progress_with_or_without_quotes(words):
    terminal = Terminal([Task(1, "A")])
    assert terminal.run("status", "1", *words) == 0
    assert terminal.stored(1).status is Status.IN_PROGRESS


def test_status_unknown_id_req_08():
    terminal = Terminal()
    assert terminal.run("status", "5", "offen") == 1
    assert terminal.stderr == "Aufgabe mit ID 5 nicht gefunden.\n"


# --- liste (UC-05, UC-07, UC-08) ----------------------------------------------------------


def test_list_shows_table_sorted_by_id_ak_07_1():
    terminal = Terminal(
        [
            Task(3, "Folien lesen", status=Status.IN_PROGRESS),
            Task(1, "Steuer abgeben", priority=Priority.HIGH, due=date(2027, 7, 31)),
            Task(2, "Einkaufen", priority=Priority.LOW, due=date(2026, 12, 5)),
        ]
    )
    assert terminal.run("liste") == 0
    assert terminal.stdout == (
        "Erinnerung: 1 Aufgabe ist fällig (1 überfällig, 0 heute fällig).\n"  # AK-15.3
        "ID | Titel          | Priorität | Frist                 | Status\n"
        "---+----------------+-----------+-----------------------+---------------\n"
        " 1 | Steuer abgeben | hoch      | 31.07.2027            | offen\n"
        " 2 | Einkaufen      | niedrig   | 05.12.2026 ÜBERFÄLLIG | offen\n"
        " 3 | Folien lesen   | mittel    | –                     | in Bearbeitung\n"
    )


def test_list_without_tasks_ak_07_2():
    terminal = Terminal()
    assert terminal.run("liste") == 0
    assert terminal.stdout == "Keine Aufgaben vorhanden.\n"


def test_list_with_sorting_only_and_no_tasks_says_none_stored():
    terminal = Terminal()
    terminal.run("liste", "--sortieren", "frist")
    assert terminal.stdout == "Keine Aufgaben vorhanden.\n"


def test_list_with_filter_without_match():
    terminal = Terminal([Task(1, "A")])
    terminal.run("liste", "--status", "erledigt")
    assert terminal.stdout == "Keine Aufgaben passend zum Filter.\n"


def rows(terminal: Terminal) -> list[str]:
    """Titel der Tabellenzeilen in der angezeigten Reihenfolge (ohne Erinnerungszeile)."""
    lines = [line for line in terminal.stdout.splitlines() if not line.startswith("Erinnerung:")]
    return [line.split(" | ")[1].strip() for line in lines[2:]]


# --- Erinnerung (CR-03, AK-15.3) ----------------------------------------------------------


def test_list_reminds_of_due_task_ak_15_3():
    terminal = Terminal([Task(1, "Mama anrufen", due=TODAY), Task(2, "Später")])
    terminal.run("liste")
    assert terminal.stdout.splitlines()[0] == (
        "Erinnerung: 1 Aufgabe ist fällig (0 überfällig, 1 heute fällig)."
    )


def test_list_reminder_plural_and_independent_of_filter():
    terminal = Terminal(
        [Task(1, "A", due=TODAY), Task(2, "B", due=date(2026, 12, 1)), Task(3, "C")]
    )
    terminal.run("liste", "--prioritaet", "hoch")
    assert terminal.stdout == (
        "Erinnerung: 2 Aufgaben sind fällig (1 überfällig, 1 heute fällig).\n"
        "Keine Aufgaben passend zum Filter.\n"
    )


def test_list_without_due_tasks_has_no_reminder():
    terminal = Terminal([Task(1, "Morgen", due=date(2026, 12, 11))])
    terminal.run("liste")
    assert "Erinnerung" not in terminal.stdout


def test_list_filter_by_status_ak_08_1():
    terminal = Terminal(
        [Task(1, "A"), Task(2, "B", status=Status.DONE), Task(3, "C")],
    )
    terminal.run("liste", "--status", "offen")
    assert rows(terminal) == ["A", "C"]


def test_list_filter_by_status_and_priority_ak_08_2():
    terminal = Terminal(
        [
            Task(1, "A", priority=Priority.HIGH),
            Task(2, "B", priority=Priority.HIGH, status=Status.DONE),
            Task(3, "C", priority=Priority.LOW),
            Task(4, "D", priority=Priority.HIGH),
        ]
    )
    terminal.run("liste", "--status", "Offen", "--prioritaet", "HOCH")
    assert rows(terminal) == ["A", "D"]


def test_list_short_priority_option():
    terminal = Terminal([Task(1, "A", priority=Priority.LOW), Task(2, "B")])
    terminal.run("liste", "-p", "niedrig")
    assert rows(terminal) == ["A"]


def test_list_sort_by_due_ak_09_1():
    terminal = Terminal(
        [
            Task(1, "20.12.", due=date(2026, 12, 20)),
            Task(2, "10.12.", due=date(2026, 12, 10)),
            Task(3, "ohne"),
        ]
    )
    terminal.run("liste", "--sortieren", "frist")
    assert rows(terminal) == ["10.12.", "20.12.", "ohne"]


def test_list_sort_by_priority_ak_09_2():
    terminal = Terminal(
        [
            Task(1, "niedrig", priority=Priority.LOW),
            Task(2, "hoch", priority=Priority.HIGH),
            Task(3, "mittel", priority=Priority.MEDIUM),
        ]
    )
    terminal.run("liste", "--sortieren", "prioritaet")
    assert rows(terminal) == ["hoch", "mittel", "niedrig"]


def test_list_filter_then_sort_ak_09_3():
    terminal = Terminal(
        [
            Task(1, "20.12.", due=date(2026, 12, 20)),
            Task(2, "10.12.", due=date(2026, 12, 10)),
            Task(3, "05.12.", due=date(2026, 12, 5), status=Status.DONE),
        ]
    )
    terminal.run("liste", "--status", "offen", "--sortieren", "frist")
    assert rows(terminal) == ["10.12.", "20.12."]


@pytest.mark.parametrize(
    ("due", "status", "overdue"),
    [
        (date(2026, 12, 9), Status.OPEN, True),  # AK-10.1
        (date(2026, 12, 9), Status.DONE, False),  # AK-10.2
        (date(2026, 12, 10), Status.OPEN, False),  # AK-10.3
    ],
)
def test_list_marks_overdue_ak_10(due, status, overdue):
    terminal = Terminal([Task(1, "A", due=due, status=status)])
    terminal.run("liste")
    assert ("ÜBERFÄLLIG" in terminal.stdout) is overdue


def test_list_invalid_status_filter_names_allowed_values():
    terminal = Terminal([Task(1, "A")])
    assert terminal.run("liste", "--status", "fertig") == 1
    assert "Erlaubt: offen, in Bearbeitung, erledigt." in terminal.stderr


def test_list_invalid_sort_key_is_syntax_error():
    terminal = Terminal()
    assert terminal.run("liste", "--sortieren", "titel") == 2
    assert "frist" in terminal.stderr
    assert "prioritaet" in terminal.stderr


# --- zeigen (UC-09) ----------------------------------------------------------------------


def test_show_prints_all_fields_ak_12_1():
    terminal = Terminal(
        [Task(1, "Steuer abgeben", "Belege liegen im Ordner", Priority.HIGH, date(2027, 7, 31))]
    )
    assert terminal.run("zeigen", "1") == 0
    assert terminal.stdout == (
        "ID:           1\n"
        "Titel:        Steuer abgeben\n"
        "Beschreibung: Belege liegen im Ordner\n"
        "Priorität:    hoch\n"
        "Frist:        31.07.2027\n"
        "Status:       offen\n"
    )


def test_show_missing_values_as_dash_ak_12_2():
    terminal = Terminal([Task(1, "A")])
    terminal.run("zeigen", "1")
    assert "Beschreibung: –\n" in terminal.stdout
    assert "Frist:        –\n" in terminal.stdout


def test_show_unknown_id_ak_12_3():
    terminal = Terminal()
    assert terminal.run("zeigen", "99") == 1
    assert terminal.stderr == "Aufgabe mit ID 99 nicht gefunden.\n"


def test_show_marks_overdue_req_21():
    terminal = Terminal([Task(1, "A", due=date(2026, 12, 9))])
    terminal.run("zeigen", "1")
    assert "Frist:        09.12.2026 ÜBERFÄLLIG\n" in terminal.stdout


# --- Syntax, Hilfe und Exit-Codes (ADR-003, NFR-03) ------------------------------------------


@pytest.mark.parametrize(
    "argv",
    [[], ["unbekannt"], ["neu"], ["zeigen"], ["zeigen", "abc"], ["liste", "extra"]],
)
def test_syntax_errors_return_exit_code_2_and_write_to_err(argv):
    terminal = Terminal()
    assert terminal.run(*argv) == 2
    assert "Fehler:" in terminal.stderr
    assert terminal.stdout == ""


def test_invalid_id_message_is_german():
    terminal = Terminal()
    terminal.run("zeigen", "abc")
    assert "ungültige ID „abc“" in terminal.stderr


def test_help_lists_all_commands_and_an_example_nfr_03():
    terminal = Terminal()
    assert terminal.run("--help") == 0
    for command in ("neu", "bearbeiten", "loeschen", "status", "liste", "zeigen"):
        assert command in terminal.stdout
    assert 'todo neu "Steuer abgeben" -p hoch -f 31.07.2027' in terminal.stdout


def test_help_of_new_names_options_and_allowed_priorities_nfr_03():
    terminal = Terminal()
    assert terminal.run("neu", "-h") == 0
    for text in (
        "--prioritaet",
        "--frist",
        "--beschreibung",
        "hoch, mittel, niedrig",
        "TT.MM.JJJJ",
    ):
        assert text in terminal.stdout


# --- Befehl „erinnern“ (CR-04, UC-10) ------------------------------------------------------

REMIND_TASKS = [
    Task(1, "Steuer abgeben", due=date(2026, 12, 5)),
    Task(2, "Später", due=date(2026, 12, 20)),
    Task(3, "Mama anrufen", due=TODAY),
]


def test_remind_shows_due_tasks_without_mail_ak_16_5():
    mailer = FakeMailer()
    terminal = Terminal(REMIND_TASKS, mailer_factory=lambda: mailer)
    assert terminal.run("erinnern") == 0
    assert terminal.stdout == (
        "Erinnerung: 2 Aufgaben sind fällig (1 überfällig, 1 heute fällig).\n"
        "  1: Steuer abgeben – überfällig (Frist 05.12.2026)\n"
        "  3: Mama anrufen – heute fällig (Frist 10.12.2026)\n"
    )
    assert mailer.sent == []


def test_remind_without_due_tasks():
    terminal = Terminal([Task(1, "Später", due=date(2026, 12, 20))])
    terminal.run("erinnern")
    assert terminal.stdout == "Keine fälligen Aufgaben.\n"


def test_remind_mail_sends_and_names_recipient_ak_16_1():
    mailer = FakeMailer("handy@example.org")
    terminal = Terminal(REMIND_TASKS, mailer_factory=lambda: mailer)
    assert terminal.run("erinnern", "--mail") == 0
    assert terminal.stdout == "Erinnerung per E-Mail an handy@example.org gesendet (2 fällig).\n"
    assert mailer.sent[0][0] == "To-do-Manager: 2 Aufgaben fällig (10.12.2026)"


def test_remind_mail_without_due_tasks_sends_nothing_ak_16_2():
    mailer = FakeMailer()
    terminal = Terminal([Task(1, "Später")], mailer_factory=lambda: mailer)
    assert terminal.run("erinnern", "--mail") == 0
    assert terminal.stdout == "Keine fälligen Aufgaben. Es wurde keine E-Mail gesendet.\n"
    assert mailer.sent == []


def test_remind_mail_with_missing_settings_ak_16_3():
    def missing():
        raise MailError("Mail-Einstellungen fehlen: TODO_MAIL_PASSWORT.")

    terminal = Terminal(REMIND_TASKS, mailer_factory=missing)
    assert terminal.run("erinnern", "--mail") == 1
    assert "TODO_MAIL_PASSWORT" in terminal.stderr
    assert terminal.stdout == ""


def test_remind_mail_send_error_ak_16_4():
    mailer = FakeMailer(error=MailError("E-Mail konnte nicht gesendet werden: abgelehnt."))
    terminal = Terminal(REMIND_TASKS, mailer_factory=lambda: mailer)
    assert terminal.run("erinnern", "--mail") == 1
    assert "E-Mail konnte nicht gesendet werden" in terminal.stderr


def test_remind_mail_without_mailer_configured():
    terminal = Terminal(REMIND_TASKS)
    assert terminal.run("erinnern", "--mail") == 1
    assert "nicht eingerichtet" in terminal.stderr


def test_help_mentions_remind_command():
    terminal = Terminal()
    terminal.run("--help")
    assert "erinnern" in terminal.stdout
    assert "todo erinnern --mail" in terminal.stdout
