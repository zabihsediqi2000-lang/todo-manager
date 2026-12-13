# 3 Epics und User Stories

Abstraktionsebenen nach Kursbuch, Kap. 2.5.4: **Epics** werden in **User Stories** zerlegt, User Stories in **detaillierte Anforderungen** (siehe [05-funktionale-anforderungen.md](05-funktionale-anforderungen.md)).

User Stories folgen der Vorlage **„Als ROLLE möchte ich FUNKTION, um NUTZEN“**. Akzeptanzkriterien sind im Format **Gegeben / Wenn / Dann** formuliert, damit sich daraus direkt Akzeptanztests ableiten lassen.

## 3.1 Epics

| ID | Epic | Beschreibung | Ziel |
|---|---|---|---|
| EP-01 | **Aufgaben erfassen und pflegen** | Als Nutzer möchte ich Aufgaben anlegen, ändern und löschen. | Z-1 |
| EP-02 | **Aufgaben organisieren** | Als Nutzer möchte ich jeder Aufgabe eine Priorität, eine Frist und einen Status geben. | Z-2, Z-3 |
| EP-03 | **Überblick behalten** | Als Nutzer möchte ich meine Aufgaben übersichtlich angezeigt, gefiltert und sortiert sehen, einzelne Aufgaben im Detail nachlesen und an Fälliges erinnert werden, auch per E-Mail *(erweitert durch CR-03 und CR-04)*. | Z-0, Z-2, Z-3 |
| EP-04 | **Daten sichern** | Als Nutzer möchte ich, dass meine Aufgaben dauerhaft gespeichert bleiben. | Z-4 |
| EP-05 | **Im Browser bedienen** *(neu durch CR-02)* | Als Nutzer möchte ich den To-do-Manager in einer übersichtlichen Oberfläche im Browser bedienen. | Z-0 |

## 3.2 User Stories

### EP-01 Aufgaben erfassen und pflegen

**US-01 – Aufgabe anlegen**
Als Nutzer möchte ich eine Aufgabe mit einem Titel anlegen, um keine Aufgabe zu vergessen.

- **AK-01.1** Gegeben eine beliebige Aufgabenliste, wenn ich eine Aufgabe mit dem Titel „Hausarbeit abgeben“ anlege, dann erscheint sie mit einer neuen ID, Priorität „mittel“ und Status „offen“ in der Liste.
- **AK-01.2** Gegeben eine beliebige Aufgabenliste, wenn ich eine Aufgabe mit leerem Titel anlegen will, dann wird keine Aufgabe angelegt und eine Fehlermeldung erscheint.
- **AK-01.3** Gegeben eine beliebige Aufgabenliste, wenn ich beim Anlegen zusätzlich Priorität „hoch“ und Frist „18.12.2026“ angebe, dann wird die Aufgabe mit genau diesen Werten gespeichert.
- **AK-01.4** Gegeben eine beliebige Aufgabenliste, wenn ich eine Aufgabe mit dem Titel „␣␣Einkaufen␣“ (mit Leerzeichen am Anfang und Ende) anlege, dann wird sie mit dem Titel „Einkaufen“ gespeichert.
- **AK-01.5** Gegeben eine beliebige Aufgabenliste, wenn ich eine Beschreibung mit 501 Zeichen angebe, dann wird keine Aufgabe angelegt und die Höchstlänge von 500 Zeichen wird genannt.
- **AK-01.6** Gegeben Aufgaben mit den IDs 1 und 2, von denen ich Aufgabe 2 gelöscht habe, wenn ich eine neue Aufgabe anlege, dann erhält sie die ID 3 (eine ID wird nie erneut vergeben).

**US-02 – Aufgabe bearbeiten**
Als Nutzer möchte ich Titel und Beschreibung einer Aufgabe ändern, um meine Aufgaben aktuell zu halten.

- **AK-02.1** Gegeben eine Aufgabe mit ID 3, wenn ich ihren Titel in „Folien lesen“ ändere, dann zeigt die Liste für ID 3 den neuen Titel und alle anderen Felder sind unverändert.
- **AK-02.2** Gegeben es gibt keine Aufgabe mit ID 99, wenn ich ID 99 bearbeiten will, dann erscheint eine Fehlermeldung und keine Aufgabe wird verändert.

**US-03 – Aufgabe löschen**
Als Nutzer möchte ich eine Aufgabe löschen, um meine Liste übersichtlich zu halten.

- **AK-03.1** Gegeben eine Aufgabe mit ID 2, wenn ich das Löschen von ID 2 bestätige, dann ist die Aufgabe nicht mehr in der Liste.
- **AK-03.2** Gegeben eine Aufgabe mit ID 2, wenn ich bei der Bestätigungsfrage etwas anderes als „j“ eingebe (z. B. „n“ oder „ja“), dann bleibt die Aufgabe unverändert in der Liste.

### EP-02 Aufgaben organisieren

**US-04 – Priorität festlegen**
Als Nutzer möchte ich einer Aufgabe die Priorität „hoch“, „mittel“ oder „niedrig“ geben, um Wichtiges zuerst zu erledigen.

- **AK-04.1** Gegeben eine Aufgabe mit Priorität „mittel“, wenn ich die Priorität auf „hoch“ setze, dann zeigt die Liste „hoch“.
- **AK-04.2** Gegeben eine beliebige Aufgabe, wenn ich die Priorität „dringend“ eingebe, dann wird die Eingabe abgelehnt und die erlaubten Werte werden genannt.
- **AK-04.3** Gegeben eine beliebige Aufgabe, wenn ich die Priorität „HOCH“ eingebe, dann wird sie akzeptiert und als „hoch“ gespeichert und angezeigt.

**US-05 – Frist setzen**
Als Nutzer möchte ich einer Aufgabe eine Frist geben, um Abgabetermine einzuhalten.

- **AK-05.1** Gegeben eine Aufgabe ohne Frist, wenn ich die Frist „20.12.2026“ setze, dann zeigt die Liste diese Frist an.
- **AK-05.2** Gegeben eine beliebige Aufgabe, wenn ich die Frist „31.02.2026“ eingebe, dann wird die Eingabe als ungültiges Datum abgelehnt.
- **AK-05.3** Gegeben eine Aufgabe mit Frist, wenn ich die Frist entferne, dann hat die Aufgabe keine Frist mehr.

**US-06 – Status ändern**
Als Nutzer möchte ich den Status einer Aufgabe auf „offen“, „in Bearbeitung“ oder „erledigt“ setzen, um meinen Fortschritt zu sehen.

- **AK-06.1** Gegeben eine offene Aufgabe mit ID 1, wenn ich ihren Status auf „erledigt“ setze, dann zeigt die Liste für ID 1 den Status „erledigt“.
- **AK-06.2** Gegeben eine beliebige Aufgabe, wenn ich den Status „fertig“ eingebe, dann wird die Eingabe abgelehnt und die erlaubten Werte „offen“, „in Bearbeitung“, „erledigt“ werden genannt.
- **AK-06.3** Gegeben eine erledigte Aufgabe mit ID 1, wenn ich ihren Status auf „offen“ setze, dann zeigt die Liste für ID 1 wieder den Status „offen“.

### EP-03 Überblick behalten

**US-07 – Aufgaben anzeigen**
Als Nutzer möchte ich alle Aufgaben als Liste sehen, um zu wissen, was zu tun ist.

- **AK-07.1** Gegeben drei gespeicherte Aufgaben, wenn ich die Liste aufrufe, dann sehe ich alle drei mit ID, Titel, Priorität, Frist und Status, aufsteigend nach ID geordnet.
- **AK-07.2** Gegeben keine gespeicherten Aufgaben, wenn ich die Liste aufrufe, dann erscheint der Hinweis „Keine Aufgaben vorhanden.“

**US-08 – Aufgaben filtern**
Als Nutzer möchte ich die Liste nach Status und Priorität filtern, um mich auf einen Teil meiner Aufgaben zu konzentrieren.

- **AK-08.1** Gegeben zwei offene und eine erledigte Aufgabe, wenn ich nach Status „offen“ filtere, dann sehe ich genau die zwei offenen Aufgaben.
- **AK-08.2** Gegeben Aufgaben mit verschiedenen Prioritäten und Status, wenn ich nach Status „offen“ **und** Priorität „hoch“ filtere, dann sehe ich nur Aufgaben, die beide Bedingungen erfüllen.

**US-09 – Aufgaben sortieren**
Als Nutzer möchte ich die Liste nach Frist oder Priorität sortieren, um das Dringendste oben zu sehen.

- **AK-09.1** Gegeben Aufgaben mit den Fristen 20.12., 10.12. und ohne Frist, wenn ich nach Frist sortiere, dann ist die Reihenfolge 10.12., 20.12., ohne Frist.
- **AK-09.2** Gegeben Aufgaben mit den Prioritäten niedrig, hoch und mittel, wenn ich nach Priorität sortiere, dann ist die Reihenfolge hoch, mittel, niedrig.
- **AK-09.3** Gegeben zwei offene Aufgaben mit den Fristen 20.12. und 10.12. sowie eine erledigte Aufgabe mit Frist 05.12., wenn ich nach Status „offen“ filtere und nach Frist sortiere, dann sehe ich genau die zwei offenen Aufgaben in der Reihenfolge 10.12., 20.12.

**US-10 – Überfällige Aufgaben erkennen**
Als Nutzer möchte ich überfällige Aufgaben in der Liste hervorgehoben sehen, um keine Frist zu verpassen.

- **AK-10.1** Gegeben heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 09.12.2026, wenn ich die Liste aufrufe, dann ist diese Aufgabe als „ÜBERFÄLLIG“ gekennzeichnet.
- **AK-10.2** Gegeben heute ist der 10.12.2026 und eine **erledigte** Aufgabe hat die Frist 09.12.2026, wenn ich die Liste aufrufe, dann ist sie **nicht** als überfällig gekennzeichnet.
- **AK-10.3** Gegeben heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 10.12.2026, wenn ich die Liste aufrufe, dann ist sie **nicht** als überfällig gekennzeichnet.

**US-12 – Aufgabe im Detail anzeigen**
Als Nutzer möchte ich alle Angaben einer einzelnen Aufgabe einschließlich ihrer Beschreibung sehen, um mich an Einzelheiten zu erinnern, die nicht in die Liste passen.

- **AK-12.1** Gegeben eine Aufgabe mit ID 1 und der Beschreibung „Belege liegen im Ordner“, wenn ich die Aufgabe 1 im Detail anzeige, dann sehe ich ID, Titel, Beschreibung, Priorität, Frist und Status dieser Aufgabe.
- **AK-12.2** Gegeben eine Aufgabe ohne Beschreibung und ohne Frist, wenn ich sie im Detail anzeige, dann steht bei Beschreibung und Frist jeweils „–“.
- **AK-12.3** Gegeben es gibt keine Aufgabe mit ID 99, wenn ich ID 99 im Detail anzeigen will, dann erscheint „Aufgabe mit ID 99 nicht gefunden.“

**US-14 – Dringende Aufgaben auf einen Blick erkennen** *(neu durch CR-03)*
Als Nutzer möchte ich in der Weboberfläche sofort sehen, welche Aufgaben dringend sind und wie viel ich schon erledigt habe, um meine Zeit richtig einzuteilen.

- **AK-14.1** Gegeben heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 10.12.2026, wenn ich die Liste aufrufe, dann ist die Aufgabe rot markiert und bei der Frist steht „heute“.
- **AK-14.2** Gegeben heute ist der 10.12.2026 und offene Aufgaben haben die Fristen 11.12.2026 und 13.12.2026, wenn ich die Liste aufrufe, dann sind beide gelb markiert und bei der Frist steht „morgen“ bzw. „in 3 Tagen“.
- **AK-14.3** Gegeben heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 14.12.2026, wenn ich die Liste aufrufe, dann ist sie weder rot noch gelb markiert und bei der Frist steht „in 4 Tagen“.
- **AK-14.4** Gegeben heute ist der 10.12.2026 und eine offene Aufgabe hat die Frist 05.12.2026, wenn ich die Liste aufrufe, dann ist sie rot markiert, als „ÜBERFÄLLIG“ gekennzeichnet und bei der Frist steht „seit 5 Tagen“.
- **AK-14.5** Gegeben eine erledigte Aufgabe, wenn ich die Liste aufrufe, dann hat sie einen grünen Haken und ist nicht rot oder gelb markiert, auch wenn ihre Frist vorbei ist.
- **AK-14.6** Gegeben 7 Aufgaben, davon 1 erledigt, 1 überfällig, 1 heute fällig und 2 bald fällig, wenn ich die Liste aufrufe, dann zeigen die Kennzahlen „Offen 6“, „Fällig 2“, „Bald fällig 2“ und „Erledigt 1 / 7“, auch wenn ein Filter gesetzt ist.

**US-15 – An fällige Aufgaben erinnert werden** *(neu durch CR-03)*
Als Nutzer möchte ich an überfällige und heute fällige Aufgaben erinnert werden, um keine Frist zu vergessen.

- **AK-15.1** Gegeben eine Aufgabe ist überfällig und eine heute fällig, wenn ich die Weboberfläche öffne, dann erscheint über der Liste der Hinweis „2 Aufgaben brauchen dich heute: 1 überfällig, 1 heute fällig.“
- **AK-15.2** Gegeben keine Aufgabe ist fällig, wenn ich die Weboberfläche öffne, dann erscheint kein Erinnerungshinweis.
- **AK-15.3** Gegeben eine Aufgabe ist heute fällig, wenn ich `todo liste` aufrufe, dann steht vor der Tabelle „Erinnerung: 1 Aufgabe ist fällig (0 überfällig, 1 heute fällig).“
- **AK-15.4** Gegeben ich habe Systembenachrichtigungen erlaubt und eine Aufgabe „Mama anrufen“ ist heute fällig, wenn die Weboberfläche geöffnet ist, dann meldet sich das Betriebssystem mit einer Benachrichtigung, die „Mama anrufen“ nennt, an diesem Tag aber nur einmal.
- **AK-15.5** Gegeben ich habe Benachrichtigungen nicht erlaubt oder JavaScript ist abgeschaltet, wenn ich die Weboberfläche benutze, dann funktionieren alle Funktionen wie bisher und der Hinweis aus AK-15.1 erscheint trotzdem.

**US-16 – Per E-Mail an fällige Aufgaben erinnert werden** *(neu durch CR-04)*
Als Nutzer möchte ich eine E-Mail mit meinen fälligen Aufgaben bekommen, um auch erinnert zu werden, wenn der To-do-Manager nicht geöffnet ist.

- **AK-16.1** Gegeben die Mail-Einstellungen sind vollständig, heute ist der 10.12.2026 und eine Aufgabe ist überfällig, eine heute fällig, wenn ich `todo erinnern --mail` aufrufe, dann wird eine E-Mail mit dem Betreff „To-do-Manager: 2 Aufgaben fällig (10.12.2026)“ gesendet, die beide Titel mit Frist nennt, und das System meldet, an welche Adresse sie ging.
- **AK-16.2** Gegeben keine Aufgabe ist fällig, wenn ich `todo erinnern --mail` aufrufe, dann wird keine E-Mail gesendet und das System meldet „Keine fälligen Aufgaben. Es wurde keine E-Mail gesendet.“
- **AK-16.3** Gegeben die Umgebungsvariable `TODO_MAIL_PASSWORT` fehlt, wenn ich `todo erinnern --mail` aufrufe, dann nennt die Fehlermeldung `TODO_MAIL_PASSWORT`, es wird keine E-Mail gesendet und der Exit-Code ist 1.
- **AK-16.4** Gegeben der Mailserver lehnt die Anmeldung ab, wenn ich `todo erinnern --mail` aufrufe, dann meldet das System „E-Mail konnte nicht gesendet werden“ mit der Ursache, der Exit-Code ist 1 und das Passwort erscheint in keiner Ausgabe.
- **AK-16.5** Gegeben eine Aufgabe ist fällig, wenn ich `todo erinnern` ohne `--mail` aufrufe, dann zeigt das System die fälligen Aufgaben im Terminal und sendet keine E-Mail.

### EP-04 Daten sichern

**US-11 – Aufgaben dauerhaft speichern**
Als Nutzer möchte ich, dass meine Aufgaben nach dem Beenden des Programms erhalten bleiben, um sie beim nächsten Start wiederzufinden.

- **AK-11.1** Gegeben ich habe eine Aufgabe angelegt und das Programm beendet, wenn ich das Programm neu starte und die Liste aufrufe, dann ist die Aufgabe mit allen Feldern vorhanden.
- **AK-11.2** Gegeben es existiert noch kein Datenspeicher (erster Start), wenn ich die Liste aufrufe, dann erscheint „Keine Aufgaben vorhanden.“ und es tritt kein Fehler auf.

### EP-05 Im Browser bedienen *(neu durch CR-02)*

**US-13 – Im Browser bedienen**
Als Nutzer möchte ich meine Aufgaben in einer übersichtlichen Oberfläche im Browser verwalten, um keine Befehle lernen zu müssen.

Die Akzeptanzkriterien AK-01 bis AK-12 gelten in der Weboberfläche genauso; „eingeben“ bedeutet dort „in das Formular eintragen“.

- **AK-13.1** Gegeben das Programm wurde mit `todo-web` gestartet, wenn ich `http://127.0.0.1:8000` im Browser öffne, dann sehe ich die Aufgabenliste und ein Formular zum Anlegen.
- **AK-13.2** Gegeben ich habe im Browser eine Aufgabe angelegt, wenn ich danach in der Kommandozeile `todo liste` aufrufe, dann erscheint sie dort ebenfalls.
- **AK-13.3** Gegeben ich will im Browser eine Aufgabe löschen, wenn ich auf „Löschen“ klicke, dann erscheint zuerst eine Rückfrage mit dem Titel, und erst „Ja, löschen“ löscht die Aufgabe.
- **AK-13.4** Gegeben der To-do-Manager läuft mit `todo-web`, wenn eine fremde Webseite ein Formular an ihn schickt, dann wird die Anfrage abgelehnt und nichts gespeichert.
