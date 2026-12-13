"""Ende-zu-Ende-Tests über ``main()`` mit echter Datei und allen Schichten.

Die Umgebungsvariable ``TODO_MANAGER_FILE`` lenkt die Datendatei in einen temporären
Ordner; die echte Datei des Nutzers wird nie berührt.

Teststufe: Systemtest über alle Schichten (Testkonzept 1.2).

Entstanden am 08.12.2026 (#24, v0.3).
"""

import json
import subprocess
import sys

import pytest

from todo_manager.__main__ import main


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    path = tmp_path / "daten" / "tasks.json"
    monkeypatch.setenv("TODO_MANAGER_FILE", str(path))
    return path


def test_first_start_without_data_file_ak_11_2(data_file, capsys):
    assert main(["liste"]) == 0
    assert capsys.readouterr().out == "Keine Aufgaben vorhanden.\n"
    assert not data_file.exists()


def test_task_survives_restart_ak_11_1(data_file, capsys):
    assert main(["neu", "Steuer abgeben", "-p", "hoch", "-f", "31.07.2027", "-b", "Belege"]) == 0
    # Jeder Aufruf von main() ist ein neuer Programmstart mit neuen Objekten
    assert main(["zeigen", "1"]) == 0
    out = capsys.readouterr().out
    assert "Titel:        Steuer abgeben" in out
    assert "Beschreibung: Belege" in out
    assert "Priorität:    hoch" in out
    assert "Frist:        31.07.2027" in out
    stored = json.loads(data_file.read_text(encoding="utf-8"))
    assert stored["tasks"][0]["title"] == "Steuer abgeben"


def test_remind_mail_without_settings_names_variables_ak_16_3(data_file, capsys, monkeypatch):
    """CR-04: ohne Mail-Einstellungen keine Verbindung, Meldung nennt die Variablen."""
    for name in ("TODO_MAIL_SERVER", "TODO_MAIL_BENUTZER", "TODO_MAIL_PASSWORT"):
        monkeypatch.delenv(name, raising=False)
    assert main(["neu", "Mama anrufen", "-f", "01.01.2020"]) == 0
    assert main(["erinnern", "--mail"]) == 1
    err = capsys.readouterr().err
    assert err.startswith(
        "Mail-Einstellungen fehlen: TODO_MAIL_SERVER, TODO_MAIL_BENUTZER, TODO_MAIL_PASSWORT."
    )


def test_error_goes_to_stderr_with_exit_code_1(data_file, capsys):
    assert main(["status", "1", "offen"]) == 1
    captured = capsys.readouterr()
    assert captured.err == "Aufgabe mit ID 1 nicht gefunden.\n"
    assert captured.out == ""


def test_damaged_data_file_is_reported_and_not_overwritten_nfr_02(data_file, capsys):
    data_file.parent.mkdir()
    data_file.write_text("kein JSON", encoding="utf-8")
    assert main(["neu", "A"]) == 1
    assert str(data_file) in capsys.readouterr().err
    assert data_file.read_text(encoding="utf-8") == "kein JSON"


def test_python_dash_m_starts_program(data_file):
    result = subprocess.run(
        [sys.executable, "-m", "todo_manager", "liste"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "Keine Aufgaben vorhanden."
