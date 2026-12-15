"""Tests für den Datenzugriff (repository.py, clock.py) und die Test-Doubles.

Die Tests mit ``tmp_path`` arbeiten mit echten Dateien in einem temporären Ordner;
die echte Datendatei des Nutzers wird nie berührt.

Teststufe: Unit-Test (Testkonzept 1.2). Schwerpunkt NFR-02: Eine beschädigte oder
halb geschriebene Datei darf nie Daten kosten.

Entstanden am 08.12.2026 (#18 und Review #20, v0.3); Abbruch schon beim Anlegen der
Zwischendatei ergänzt am 15.12.2026 (#114).
"""

import json
import os
import tempfile
from datetime import date
from pathlib import Path

import pytest

from doubles import FixedClock, InMemoryTaskRepository
from todo_manager.clock import SystemClock
from todo_manager.model import Priority, Status, StorageError, Task, TaskCollection
from todo_manager.repository import JsonTaskRepository, default_data_path

EXAMPLE_TASKS = [
    Task(1, "Steuer abgeben", "Belege liegen im Ordner", Priority.HIGH, date(2027, 7, 31)),
    Task(3, "Einkaufen", "", Priority.MEDIUM, None, Status.IN_PROGRESS),
]


def example_collection() -> TaskCollection:
    """Beispiel aus Datenmodell 3.3: Aufgabe 2 wurde gelöscht, next_id ist 4."""
    return TaskCollection(EXAMPLE_TASKS, next_id=4)


def valid_file_content() -> dict:
    return {
        "version": 1,
        "next_id": 2,
        "tasks": [
            {
                "id": 1,
                "title": "Einkaufen",
                "description": "",
                "priority": "mittel",
                "due": None,
                "status": "offen",
            }
        ],
    }


def write_json(path: Path, content) -> None:
    path.write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")


# --- Vertrag von ITaskRepository: gilt für die echte Klasse UND die Attrappe ----------


@pytest.fixture(params=["json", "memory"])
def repository(request, tmp_path):
    if request.param == "json":
        return JsonTaskRepository(tmp_path / "tasks.json")
    return InMemoryTaskRepository()


def test_contract_load_without_data_returns_empty_collection_req_20(repository):
    collection = repository.load()
    assert collection.all() == []
    assert collection.next_id() == 1


def test_contract_saved_tasks_are_loaded_again_req_19(repository):
    repository.save(example_collection())
    loaded = repository.load()
    assert loaded.all() == EXAMPLE_TASKS
    assert loaded.next_id() == 4


def test_contract_changes_without_save_are_not_stored(repository):
    collection = repository.load()
    collection.add(Task(collection.issue_id(), "Nicht gespeichert"))
    assert repository.load().all() == []


# --- JsonTaskRepository: Dateiformat ------------------------------------------------------


def test_file_matches_data_model_example(tmp_path):
    path = tmp_path / "tasks.json"
    JsonTaskRepository(path).save(example_collection())
    assert json.loads(path.read_text(encoding="utf-8")) == {
        "version": 1,
        "next_id": 4,
        "tasks": [
            {
                "id": 1,
                "title": "Steuer abgeben",
                "description": "Belege liegen im Ordner",
                "priority": "hoch",
                "due": "2027-07-31",
                "status": "offen",
            },
            {
                "id": 3,
                "title": "Einkaufen",
                "description": "",
                "priority": "mittel",
                "due": None,
                "status": "in Bearbeitung",
            },
        ],
    }


def test_file_is_utf8_with_readable_umlauts(tmp_path):
    path = tmp_path / "tasks.json"
    JsonTaskRepository(path).save(TaskCollection([Task(1, "Bücher zurückgeben")], next_id=2))
    assert "Bücher zurückgeben" in path.read_text(encoding="utf-8")


def test_save_creates_missing_folder(tmp_path):
    path = tmp_path / "neu" / "unterordner" / "tasks.json"
    JsonTaskRepository(path).save(example_collection())
    assert path.exists()


def test_next_id_survives_reload_ak_01_6(tmp_path):
    repository = JsonTaskRepository(tmp_path / "tasks.json")
    collection = repository.load()
    for title in ["Erste", "Zweite"]:
        collection.add(Task(collection.issue_id(), title))
    collection.remove(2)
    repository.save(collection)
    assert repository.load().issue_id() == 3


# --- JsonTaskRepository: beschädigte Dateien (NFR-02, NFR-04) -------------------------------


def broken_contents():
    """Je ein Beispiel für jede Regel aus Datenmodell 3.2/3.4."""
    task = valid_file_content()["tasks"][0]
    return {
        "kein JSON": "{ das ist kaputt",
        "Liste statt Objekt": [],
        "Version fehlt": {"next_id": 1, "tasks": []},
        "unbekannte Version": {"version": 2, "next_id": 1, "tasks": []},
        "Version ist bool": {"version": True, "next_id": 1, "tasks": []},
        "Version ist Kommazahl": {"version": 1.0, "next_id": 1, "tasks": []},
        "next_id fehlt": {"version": 1, "tasks": []},
        "next_id ist Text": {"version": 1, "next_id": "1", "tasks": []},
        "next_id ist bool": {"version": 1, "next_id": True, "tasks": []},
        "tasks ist kein Array": {"version": 1, "next_id": 1, "tasks": {}},
        "Aufgabe ist kein Objekt": {"version": 1, "next_id": 2, "tasks": [1]},
        "Feld fehlt": {
            "version": 1,
            "next_id": 2,
            "tasks": [{k: v for k, v in task.items() if k != "status"}],
        },
        "zusätzliches Feld": {"version": 1, "next_id": 2, "tasks": [{**task, "farbe": "rot"}]},
        "id ist Text": {"version": 1, "next_id": 2, "tasks": [{**task, "id": "1"}]},
        "id ist 0": {"version": 1, "next_id": 2, "tasks": [{**task, "id": 0}]},
        "Titel leer": {"version": 1, "next_id": 2, "tasks": [{**task, "title": ""}]},
        "Titel zu lang": {"version": 1, "next_id": 2, "tasks": [{**task, "title": "x" * 101}]},
        "Beschreibung zu lang": {
            "version": 1,
            "next_id": 2,
            "tasks": [{**task, "description": "x" * 501}],
        },
        "Priorität falsch geschrieben": {
            "version": 1,
            "next_id": 2,
            "tasks": [{**task, "priority": "HOCH"}],
        },
        "Status unbekannt": {"version": 1, "next_id": 2, "tasks": [{**task, "status": "fertig"}]},
        "Frist im falschen Format": {
            "version": 1,
            "next_id": 2,
            "tasks": [{**task, "due": "31.07.2027"}],
        },
        "Frist kein Datum": {"version": 1, "next_id": 2, "tasks": [{**task, "due": "2027-02-30"}]},
        "doppelte ID": {"version": 1, "next_id": 2, "tasks": [task, task]},
        "next_id zu klein": {"version": 1, "next_id": 1, "tasks": [task]},
    }


@pytest.mark.parametrize("case", list(broken_contents()))
def test_broken_file_raises_storage_error_and_stays_unchanged(tmp_path, case):
    path = tmp_path / "tasks.json"
    content = broken_contents()[case]
    if isinstance(content, str):
        path.write_text(content, encoding="utf-8")
    else:
        write_json(path, content)
    before = path.read_bytes()

    with pytest.raises(StorageError) as error:
        JsonTaskRepository(path).load()

    assert error.value.path == path
    assert str(path) in error.value.message
    assert "beschädigt" in error.value.message
    assert path.read_bytes() == before


def test_file_with_invalid_utf8_raises_storage_error(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_bytes(b"\xff\xfe\x00kaputt")
    with pytest.raises(StorageError, match="UTF-8"):
        JsonTaskRepository(path).load()


def test_unsupported_version_is_named_in_message(tmp_path):
    path = tmp_path / "tasks.json"
    write_json(path, {"version": 2, "next_id": 1, "tasks": []})
    with pytest.raises(StorageError, match="Version 2 wird nicht unterstützt"):
        JsonTaskRepository(path).load()


@pytest.mark.parametrize(
    ("change", "expected_detail"),
    [
        ({"due": "2027-02-30"}, "(Aufgabe 1: Frist „2027-02-30“ ist kein gültiges Datum)."),
        ({"due": "31.07.2027"}, "(Aufgabe 1: Frist „31.07.2027“ hat nicht das Format JJJJ-MM-TT)."),
        (
            {"priority": "HOCH"},
            "(Aufgabe 1: Wert „HOCH“ im Feld „priority“ ist nicht erlaubt "
            "(erlaubt: hoch, mittel, niedrig)).",
        ),
        ({"title": ""}, "(Aufgabe 1: Der Titel darf nicht leer sein)."),
    ],
)
def test_message_names_task_and_problem_in_german_nfr_04(tmp_path, change, expected_detail):
    path = tmp_path / "tasks.json"
    content = valid_file_content()
    content["tasks"][0].update(change)
    write_json(path, content)
    with pytest.raises(StorageError) as error:
        JsonTaskRepository(path).load()
    assert error.value.message.endswith(expected_detail)


def test_message_for_invalid_json_names_position(tmp_path):
    path = tmp_path / "tasks.json"
    path.write_text('{\n  "version": 1,\n  kaputt\n}', encoding="utf-8")
    with pytest.raises(StorageError, match="kein gültiges JSON in Zeile 3, Spalte 3"):
        JsonTaskRepository(path).load()


def test_valid_file_written_by_hand_is_loaded(tmp_path):
    path = tmp_path / "tasks.json"
    write_json(path, valid_file_content())
    assert JsonTaskRepository(path).load().get(1).title == "Einkaufen"


# --- Atomares Schreiben (NFR-02, QS-2, ADR-002) -------------------------------------------


# Abbruch an jeder Stelle des Speicherns: beim Anlegen der Zwischendatei (mkstemp, z. B.
# Ordner schreibgeschützt), beim Schreiben auf die Platte (fsync) oder beim Ersetzen (replace)
@pytest.mark.parametrize(
    ("module", "failing_step"),
    [(tempfile, "mkstemp"), (os, "fsync"), (os, "replace")],
    ids=["mkstemp", "fsync", "replace"],
)
def test_abort_while_saving_keeps_old_file_nfr_02(tmp_path, monkeypatch, module, failing_step):
    path = tmp_path / "tasks.json"
    repository = JsonTaskRepository(path)
    repository.save(example_collection())
    before = path.read_bytes()

    def crash(*args, **kwargs):
        raise OSError("simulierter Abbruch")

    monkeypatch.setattr(module, failing_step, crash)
    with pytest.raises(StorageError, match="bisherige Stand ist unverändert"):
        repository.save(TaskCollection([Task(1, "Neuer Stand")], next_id=2))
    monkeypatch.undo()

    assert path.read_bytes() == before
    assert repository.load().all() == EXAMPLE_TASKS
    assert list(tmp_path.iterdir()) == [path], "keine temporäre Datei bleibt liegen"


def test_save_replaces_old_content_completely(tmp_path):
    path = tmp_path / "tasks.json"
    repository = JsonTaskRepository(path)
    repository.save(example_collection())
    repository.save(TaskCollection([Task(1, "Nur noch eine")], next_id=5))
    loaded = repository.load()
    assert [task.title for task in loaded.all()] == ["Nur noch eine"]
    assert loaded.next_id() == 5


def test_unreadable_path_raises_storage_error(tmp_path):
    folder = tmp_path / "tasks.json"
    folder.mkdir()  # ein Ordner statt einer Datei kann nicht gelesen werden
    with pytest.raises(StorageError, match="kann nicht gelesen werden"):
        JsonTaskRepository(folder).load()


# --- default_data_path ----------------------------------------------------------------


def test_default_path_is_in_home_folder(monkeypatch):
    monkeypatch.delenv("TODO_MANAGER_FILE", raising=False)
    assert default_data_path() == Path.home() / ".todo-manager" / "tasks.json"


def test_default_path_can_be_changed_by_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("TODO_MANAGER_FILE", str(tmp_path / "eigene.json"))
    assert default_data_path() == tmp_path / "eigene.json"


def test_empty_environment_variable_is_ignored(monkeypatch):
    monkeypatch.setenv("TODO_MANAGER_FILE", "  ")
    assert default_data_path() == Path.home() / ".todo-manager" / "tasks.json"


# --- Uhren ------------------------------------------------------------------------------


def test_system_clock_returns_today():
    assert SystemClock().today() == date.today()


def test_fixed_clock_returns_given_date():
    assert FixedClock(date(2026, 12, 8)).today() == date(2026, 12, 8)


def test_in_memory_repository_counts_saves():
    repository = InMemoryTaskRepository()
    repository.save(repository.load())
    assert repository.save_count == 1
