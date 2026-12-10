# Anforderungsdokument – To-do-Manager

Struktur nach Kursbuch, Kap. 2.6 („Structuring your requirements document“).

| Nr. | Dokument | Inhalt |
|---|---|---|
| 1 | [Produktvision und Ziele](01-vision-und-ziele.md) | Problem, Zielgruppe, Nutzen; Zielbaum mit UND/ODER-Zerlegung und Zielkonflikt |
| 2 | [Stakeholder und Kontext](02-stakeholder-und-kontext.md) | Stakeholder, Nutzerrollen, Kontextfacetten, Erhebung |
| 3 | [Epics und User Stories](03-epics-und-user-stories.md) | 5 Epics, 16 User Stories mit Akzeptanzkriterien |
| 4 | [Use Cases](04-use-cases.md) | Use-Case-Diagramm, Use-Case-Vorlagen, Aktivitätsdiagramm |
| 5 | [Funktionale Anforderungen](05-funktionale-anforderungen.md) | 28 detaillierte Anforderungen nach Satzschablone |
| 6 | [Nichtfunktionale Anforderungen](06-nichtfunktionale-anforderungen.md) | Messbare Qualitätsanforderungen, Randbedingungen, Annahmen |
| 7 | [Priorisierung](07-priorisierung.md) | MoSCoW je Anforderung mit Begründung, 100-Dollar-Methode für Epics |

Die vollständige Traceability-Matrix (Anforderung → Entwurf → Code → Test) steht in [`docs/traceability.md`](../traceability.md).

## ID-Schema

| Präfix | Artefakt | Beispiel |
|---|---|---|
| `Z-` | Ziel | Z-2.1 |
| `SH-` | Stakeholder | SH-01 |
| `EP-` | Epic | EP-03 |
| `US-` | User Story | US-07 |
| `AK-` | Akzeptanzkriterium (zu einer User Story) | AK-07.2 |
| `UC-` | Use Case | UC-05 |
| `REQ-` | Detaillierte funktionale Anforderung | REQ-18 |
| `NFR-` | Qualitätsanforderung | NFR-02 |
| `RB-` | Randbedingung | RB-05 |
| `A-` | Annahme | A-01 |

## Glossar

Das Glossar legt Begriffe eindeutig fest, um Mehrdeutigkeiten zu vermeiden (Kursbuch, Kap. 2.8).

| Begriff | Definition |
|---|---|
| **Aufgabe** | Eine vom Nutzer erfasste Tätigkeit mit den Feldern ID, Titel, Beschreibung (optional), Priorität, Frist (optional) und Status. |
| **ID** | Positive ganze Zahl, die eine Aufgabe eindeutig kennzeichnet. Eine vergebene ID wird nach dem Löschen nicht erneut vergeben. |
| **Titel** | Kurzer Text, der die Aufgabe benennt; nach Entfernen der Leerzeichen am Anfang und Ende 1 bis 100 Zeichen lang. |
| **Beschreibung** | Optionaler Freitext zu einer Aufgabe mit höchstens 500 Zeichen. |
| **Priorität** | Genau einer der Werte „hoch“, „mittel“, „niedrig“. Reihenfolge: hoch > mittel > niedrig. |
| **Frist** | Kalenderdatum im Format TT.MM.JJJJ, bis zu dem die Aufgabe erledigt sein soll. Die Aufgabe gilt am Tag der Frist noch als fristgerecht. |
| **Status** | Genau einer der Werte „offen“, „in Bearbeitung“, „erledigt“. |
| **Erlaubter Wert** | Bei Eingaben von Priorität und Status wird Groß- und Kleinschreibung nicht unterschieden („Hoch“ = „hoch“). Gespeichert und angezeigt wird immer die Schreibweise aus diesem Glossar (z. B. „hoch“, „in Bearbeitung“). |
| **Überfällig** | Eine Aufgabe ist überfällig, wenn ihre Frist **vor** dem aktuellen Datum liegt **und** ihr Status nicht „erledigt“ ist. |
| **Heute fällig** | Die Frist einer Aufgabe ist das aktuelle Datum **und** ihr Status ist nicht „erledigt“. *(neu durch CR-03)* |
| **Bald fällig** | Die Frist einer Aufgabe liegt 1 bis 3 Tage **nach** dem aktuellen Datum **und** ihr Status ist nicht „erledigt“. *(neu durch CR-03)* |
| **Fällig** | Eine Aufgabe ist fällig, wenn sie überfällig oder heute fällig ist. An fällige Aufgaben wird erinnert. *(neu durch CR-03)* |
| **Mail-Einstellungen** | Die Angaben, die das System zum Senden einer E-Mail braucht: Mailserver, Port, Benutzername, Passwort, Empfänger. Sie stehen in Umgebungsvariablen, die mit `TODO_MAIL_` beginnen, nicht in einer Datei des Projekts. *(neu durch CR-04)* |
| **Aktuelles Datum** | Das Datum der Systemuhr des Rechners beim Aufruf des Befehls (Annahme A-03). |
| **Datenspeicher** | Die Datei auf dem Rechner des Nutzers, in der alle Aufgaben gespeichert werden. |
