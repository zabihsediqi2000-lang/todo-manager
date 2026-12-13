# CLAUDE.md

Arbeitsregeln für Claude Code in diesem Repository. Claude Code liest diese Datei, wenn es hier arbeitet. Sie ist Teil der KI-Offenlegung: Was die KI wann gemacht hat und was selbst geprüft wurde, steht in [docs/ki-nutzung.md](docs/ki-nutzung.md), Abschnitt 1 beschreibt den Harness.

**Entstehung:** angelegt am 14.12.2026 (#102). Die Regeln sind im Lauf des Projekts im Chat entstanden und standen bis dahin nur dort und in der Gedächtnisdatei von Claude Code. Neu ist nur, dass sie jetzt im Repository stehen.

## Projekt

- To-do-Manager in Python 3.12, Einzelprojekt im Modul Software Engineering (WS 2026/27, HS Flensburg).
- Gewertet wird der Stand des Tags `v1.0`. Abgabe: 18.12.2026, 23:59 Uhr.
- Alle Artefakte folgen der Aufgabenstellung und den Methoden und Notationen des Kursbuchs.
- Einstieg in den Code: `src/todo_manager/__init__.py`. Regeln für den Code: [docs/coding-standard.md](docs/coding-standard.md).

## Zusammenarbeit

- Auf Deutsch antworten, einfach erklären, immer nur einen Schritt auf einmal.
- Sauber statt schnell: jedes Artefakt vor dem Abschluss gegenlesen und Lücken offen benennen.
- Der Projektverantwortliche muss jedes Artefakt erklären können. Deshalb erklären statt nur liefern und das Verständnis mit Kontrollfragen prüfen.
- Die Reflexion (`docs/reflexion.md`) gibt nur seine eigenen Aussagen wieder.

## Ablauf jeder Änderung

1. Issue anlegen.
2. Feature-Branch von `main` anlegen.
3. Commit-Nachricht mit „(#Issue)“ und dem Vermerk `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
4. Vor dem Pull Request prüfen: `ruff check .`, `ruff format --check src tests`, `pytest --cov`.
5. Pull Request mit „Closes #n“. Die CI unter Windows und Ubuntu muss grün sein.
6. Mergen nur nach ausdrücklicher Freigabe im Chat („mergen“).
7. Betroffene Dokumente mitpflegen: Traceability, Akzeptanztests, Testbericht, CHANGELOG.
8. Jede KI-Nutzung in `docs/ki-nutzung.md` eintragen. In „Selbst geprüft“ steht nur, was der Projektverantwortliche wirklich selbst geprüft hat.

## Grenzen

- Keine Passwörter, App-Passwörter oder Bestätigungscodes eingeben, ansehen oder speichern. Die Zugangsdaten für die E-Mail-Erinnerung setzt der Nutzer selbst als Umgebungsvariablen.
- Die echte Datendatei `~/.todo-manager/tasks.json` nicht anfassen. Zum Ausprobieren `TODO_MANAGER_FILE` auf eine Testdatei setzen.
- Nichts zurückdatieren und nichts als Ergebnis eintragen, das nicht wirklich so passiert ist.
- Nichts ohne Zustimmung verschicken oder veröffentlichen.
