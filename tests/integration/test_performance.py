"""Performancetest für NFR-01: Liste mit 1.000 Aufgaben in höchstens 1 Sekunde.

Gemessen wird ein vollständiger Aufruf über alle Schichten: Datei laden, filtern bzw.
sortieren und die Ausgabe erzeugen, einmal für die Kommandozeile und einmal für die
Weboberfläche.

Teststufe: Systemtest für eine Qualitätsanforderung (Testkonzept 1.2).

Entstanden am 08.12.2026 (#28, v0.3), zusammen mit der CI.
"""

import time
from datetime import date, timedelta

import pytest

from todo_manager.__main__ import main
from todo_manager.clock import SystemClock
from todo_manager.model import Priority, Status, Task, TaskCollection
from todo_manager.repository import JsonTaskRepository
from todo_manager.service import TaskService
from todo_manager.web import WebInterface

TASK_COUNT = 1_000
LIMIT_SECONDS = 1.0


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    """Datendatei mit 1.000 Aufgaben mit wechselnden Prioritäten, Fristen und Status."""
    path = tmp_path / "tasks.json"
    priorities, statuses = list(Priority), list(Status)
    tasks = [
        Task(
            task_id,
            f"Aufgabe {task_id}",
            "Beschreibung " * 5,
            priorities[task_id % 3],
            date(2026, 1, 1) + timedelta(days=task_id % 500) if task_id % 4 else None,
            statuses[task_id % 3],
        )
        for task_id in range(1, TASK_COUNT + 1)
    ]
    JsonTaskRepository(path).save(TaskCollection(tasks, TASK_COUNT + 1))
    monkeypatch.setenv("TODO_MANAGER_FILE", str(path))
    return path


def seconds(action) -> float:
    start = time.perf_counter()
    action()
    return time.perf_counter() - start


@pytest.mark.parametrize("argv", [["liste"], ["liste", "--sortieren", "frist"]])
def test_cli_lists_1000_tasks_within_one_second_nfr_01(data_file, capsys, argv):
    duration = seconds(lambda: main(argv))
    lines = capsys.readouterr().out.splitlines()
    # Die Erinnerungszeile (CR-03) hängt vom echten Datum ab und wird nicht mitgezählt
    table = [line for line in lines if not line.startswith("Erinnerung:")]
    assert len(table) == TASK_COUNT + 2  # Kopfzeile, Trennlinie, 1.000 Zeilen
    assert duration <= LIMIT_SECONDS, f"{duration:.3f} s"


def test_web_lists_1000_tasks_within_one_second_nfr_01(data_file):
    web = WebInterface(TaskService(JsonTaskRepository(data_file), SystemClock()))
    result = {}
    duration = seconds(lambda: result.update(response=web.handle("GET", "/?sortieren=frist")))
    assert result["response"].body.count('data-label="ID"') == TASK_COUNT
    assert duration <= LIMIT_SECONDS, f"{duration:.3f} s"
