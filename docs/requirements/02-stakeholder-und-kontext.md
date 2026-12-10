# 2 Stakeholder, Nutzerrollen und Kontext

## 2.1 Stakeholder

Ein Stakeholder ist jemand mit einem Interesse am System (Kursbuch, Kap. 2.1).

| ID | Stakeholder | Rolle / Interesse | Einfluss |
|---|---|---|---|
| SH-01 | **Endnutzer** (z. B. Studierende) | Verwaltet die eigenen Aufgaben; möchte schnell erfassen und den Überblick behalten | hoch |
| SH-02 | **Entwickler** (Zabihullah Sediqi) | Entwickelt, testet und wartet das System; möchte eine verständliche, testbare Struktur | hoch |
| SH-03 | **Prüfer / Auftraggeber** (Prof. Dr. Kai Petersen) | Bewertet das Projekt; erwartet vollständige, zueinander passende Artefakte nach Kursbuch | hoch |

## 2.2 Nutzerrollen

Das System ist ein **Einzelnutzer-System**. Es gibt genau eine Nutzerrolle:

| Rolle | Beschreibung |
|---|---|
| **Nutzer** | Person, die das Programm auf dem eigenen Rechner startet und ihre eigenen Aufgaben anlegt, bearbeitet, löscht und ansieht. Eine Anmeldung ist nicht nötig, da nur eine Person den Rechner bzw. das Benutzerkonto nutzt (Annahme A-01). |

## 2.3 Kontextfacetten

Jedes System ist in einen Kontext eingebettet; der Kontext enthält die Anforderungsquellen (Kursbuch, Kap. 2.4).

| Facette | Beispiele im To-do-Manager | Anforderungsquelle |
|---|---|---|
| **Objekt** | Die *Aufgabe* mit Titel, Beschreibung, Priorität, Frist und Status; das *aktuelle Datum* (für überfällige Aufgaben) | Eigene Analyse, bestehende To-do-Apps (z. B. Microsoft To Do, Todoist) |
| **Nutzung** | Aufgabe zwischen zwei Vorlesungen schnell erfassen; morgens die Liste nach Frist sortiert ansehen; erledigte Aufgaben abhaken | Endnutzer (SH-01), Selbstbeobachtung des Entwicklers |
| **IT-System** | Betriebssystem (Windows 11, Linux); Dateisystem zur Speicherung; Python-Laufzeitumgebung 3.12; Webbrowser (CR-02); optional der Mailserver des Nutzers für die Erinnerungs-E-Mail (CR-04) | Python-Dokumentation, Betriebssystem-Dokumentation |
| **Entwicklung** | Einzelentwicklung über ca. 2 Wochen; GitHub (Issues, Branches, Pull Requests, Releases); Linter und Testwerkzeuge | Projektaufgabe des Prüfers (SH-03), Kursbuch |

## 2.4 Erhebung

Die Anforderungen wurden erhoben durch:

1. **Analyse bestehender Systeme** (Kursbuch, Kap. 2.1: „Systeme von Wettbewerbern“ als Quelle): Funktionsumfang gängiger To-do-Apps wurde gesichtet und auf einen kleinen Kern reduziert.
2. **Selbstbeobachtung** als Teil der Zielgruppe (Studierender): Wie und wann werden Aufgaben heute notiert, und wo gehen sie verloren?
3. **Projektaufgabe** des Prüfers als Quelle für Randbedingungen (Termin, Werkzeuge, Dokumentationsform).
