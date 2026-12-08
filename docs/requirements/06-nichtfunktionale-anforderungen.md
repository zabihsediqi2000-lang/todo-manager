# 6 Nichtfunktionale Anforderungen, Randbedingungen und Annahmen

## 6.1 Qualitätsanforderungen

Qualitätsanforderungen müssen **prüfbar** sein; vage Begriffe wie „schnell“ oder „benutzerfreundlich“ werden durch messbare Kriterien ersetzt (Kursbuch, Kap. 2.2.2). Jede Anforderung nennt deshalb, **wie** sie geprüft wird.

| ID | Qualitätsattribut | Anforderung | Prüfung |
|---|---|---|---|
| **NFR-01** | Performance | Bei 1.000 gespeicherten Aufgaben muss das System die vollständige Liste innerhalb von 1 Sekunde nach dem Aufruf ausgeben (gemessen auf dem Entwicklungsrechner). | Automatisierter Test mit 1.000 generierten Aufgaben und Zeitmessung |
| **NFR-02** | Zuverlässigkeit | Falls das Programm während des Speicherns abbricht, muss beim nächsten Start der zuletzt vollständig gespeicherte Datenstand lesbar sein. | Test, der einen Abbruch während des Schreibens simuliert |
| **NFR-03** | Benutzbarkeit | Alle 3 Testpersonen, die das Programm nicht kennen, müssen allein mit der Hilfe-Ausgabe (`--help`) innerhalb von 2 Minuten eine Aufgabe mit Priorität und Frist anlegen können. | Benutzbarkeitstest mit 3 Personen, Zeit wird gestoppt |
| **NFR-04** | Benutzbarkeit | Jede Fehlermeldung bei ungültiger Eingabe muss (a) die betroffene Eingabe nennen und (b) ein gültiges Beispiel oder die erlaubten Werte zeigen. | Review aller Fehlermeldungen; Akzeptanztests zu REQ-02, REQ-06, REQ-10, REQ-12, REQ-13 |
| **NFR-05** | Datenschutz | Das System darf keine Daten über ein Netzwerk senden. Alle Aufgaben werden ausschließlich in einer Datei auf dem Rechner des Nutzers gespeichert. | Code-Review: keine Netzwerk-Bibliotheken importiert |
| **NFR-06** | Wartbarkeit | Die automatisierten Unit-Tests müssen mindestens 80 % der Code-Zeilen der Kernlogik (ohne Kommandozeilen-Oberfläche) abdecken. | Abdeckungsbericht mit `pytest-cov` |
| **NFR-07** | Wartbarkeit | Der Quellcode muss den konfigurierten Regeln des Linters Ruff (PEP 8) ohne Fehlermeldung entsprechen. | `ruff check` meldet 0 Fehler |
| **NFR-08** | Portabilität | Das System muss unter Windows 11 und unter Linux (Ubuntu 24.04) mit Python 3.12 ohne Codeänderung lauffähig sein. | Ausführung der Testsuite auf beiden Systemen (lokal bzw. GitHub Actions) |

## 6.2 Randbedingungen

Randbedingungen schränken den Lösungsraum von außen ein (Kursbuch, Kap. 2.2.3).

| ID | Art | Randbedingung | Quelle |
|---|---|---|---|
| **RB-01** | Technologie | Das System muss in Python 3.12 entwickelt werden. | Entwickler (Entscheidung; Sprache der Code-Beispiele im Kurs) |
| **RB-02** | Termin | Release v1.0 muss bis Freitag, 18.12.2026, 23:59 Uhr im GitHub-Repository getaggt sein. | Projektaufgabe |
| **RB-03** | Ressourcen | Das System wird von einer einzigen Person entwickelt. | Projektaufgabe |
| **RB-04** | Werkzeuge | Quellcode und alle Dokumente müssen in einem GitHub-Repository liegen; Dokumente als Markdown. | Projektaufgabe |
| **RB-05** | Bedienung | Das System muss als Kommandozeilenanwendung bedient werden. Begründung: Eine grafische Oberfläche ist im Zeitrahmen (RB-02) bei voller Dokumentation und Tests nicht umsetzbar. | Entwickler |
| **RB-06** | Kosten | Es dürfen keine kostenpflichtigen Dienste oder Bibliotheken verwendet werden. | Entwickler |

## 6.3 Annahmen

| ID | Annahme |
|---|---|
| **A-01** | Ein Rechner bzw. ein Benutzerkonto wird von genau einer Person genutzt. Eine Anmeldung oder Mehrbenutzerfähigkeit ist daher nicht nötig. |
| **A-02** | Der Nutzer kann ein Terminal öffnen und einen Befehl eingeben. |
| **A-03** | Die Systemuhr des Rechners liefert das korrekte aktuelle Datum (relevant für REQ-18). |
