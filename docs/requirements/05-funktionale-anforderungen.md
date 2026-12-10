# 5 Detaillierte funktionale Anforderungen

Die User Stories werden mit der **Satzschablone nach Pohl und Rupp (2016)** verfeinert (Kursbuch, Kap. 2.5.4):

- `DAS SYSTEM MUSS [Prozesswort] OBJEKT`
- `FALLS [Bedingung], MUSS DAS SYSTEM [Prozesswort] OBJEKT DETAIL`
- `DAS SYSTEM MUSS [jemandem] DIE MÖGLICHKEIT BIETEN, [Prozesswort] OBJEKT`

Das Modalverb drückt die Verbindlichkeit aus. Hier wird durchgängig **„muss“** verwendet; die Wichtigkeit ergibt sich aus der Priorisierung ([07-priorisierung.md](07-priorisierung.md)). Begriffe wie *Aufgabe*, *Priorität*, *Frist* und *überfällig* sind im [Glossar](README.md#glossar) festgelegt.

| ID | Anforderung | Story | Use Case |
|---|---|---|---|
| **REQ-01** | Das System muss dem Nutzer die Möglichkeit bieten, eine Aufgabe mit einem Titel anzulegen. | US-01 | UC-01 |
| **REQ-02** | Das System muss führende und abschließende Leerzeichen eines eingegebenen Titels entfernen. Falls der Titel danach leer ist oder länger als 100 Zeichen ist, muss das System das Anlegen bzw. Ändern ablehnen und eine Fehlermeldung anzeigen. | US-01, US-02 | UC-01, UC-02 |
| **REQ-03** | Das System muss jeder neuen Aufgabe eine eindeutige ganzzahlige ID zuweisen, die um 1 größer ist als die größte bisher vergebene ID. | US-01 | UC-01 |
| **REQ-04** | Das System muss nach dem Anlegen die ID der neuen Aufgabe anzeigen. | US-01 | UC-01 |
| **REQ-05** | Falls beim Anlegen keine Priorität angegeben ist, muss das System der Aufgabe die Priorität „mittel“ zuweisen. Jede neue Aufgabe muss den Status „offen“ erhalten. | US-01 | UC-01 |
| **REQ-06** | Das System muss dem Nutzer die Möglichkeit bieten, einer Aufgabe optional eine Beschreibung mit höchstens 500 Zeichen zu geben. Falls die Beschreibung länger als 500 Zeichen ist, muss das System das Anlegen bzw. Ändern ablehnen und die erlaubte Höchstlänge anzeigen. | US-01, US-02 | UC-01, UC-02 |
| **REQ-07** | Das System muss dem Nutzer die Möglichkeit bieten, Titel, Beschreibung, Priorität und Frist einer bestehenden Aufgabe über ihre ID zu ändern, ohne die übrigen Felder zu verändern. | US-02 | UC-02 |
| **REQ-08** | Falls keine Aufgabe mit der angegebenen ID existiert, muss das System die Meldung „Aufgabe mit ID ‹ID› nicht gefunden.“ anzeigen und darf keine Daten verändern. | US-02, US-03, US-06, US-12 | UC-06 |
| **REQ-09** | Das System muss dem Nutzer die Möglichkeit bieten, eine Aufgabe über ihre ID zu löschen. Vor dem Löschen muss das System den Titel anzeigen und eine Bestätigung verlangen. Das System darf die Aufgabe nur löschen, falls der Nutzer „j“ eingibt; bei jeder anderen Eingabe muss das System das Löschen abbrechen. In der Weboberfläche ersetzt die Schaltfläche „Ja, löschen“ die Eingabe „j“, „Abbrechen“ jede andere Eingabe. *(ergänzt durch CR-02)* | US-03 | UC-03 |
| **REQ-10** | Das System muss dem Nutzer die Möglichkeit bieten, die Priorität einer Aufgabe auf genau einen der Werte „hoch“, „mittel“ oder „niedrig“ zu setzen (Groß-/Kleinschreibung beliebig, siehe Glossar „Erlaubter Wert“). Falls ein anderer Wert eingegeben wird, muss das System die Eingabe ablehnen und die erlaubten Werte anzeigen. | US-04 | UC-01, UC-02 |
| **REQ-11** | Das System muss dem Nutzer die Möglichkeit bieten, einer Aufgabe eine Frist als Datum im Format TT.MM.JJJJ zu geben, die Frist zu ändern oder zu entfernen. | US-05 | UC-01, UC-02 |
| **REQ-12** | Falls die eingegebene Frist kein gültiges Kalenderdatum im Format TT.MM.JJJJ ist, muss das System die Eingabe ablehnen und das erwartete Format mit einem Beispiel anzeigen. | US-05 | UC-01, UC-02 |
| **REQ-13** | Das System muss dem Nutzer die Möglichkeit bieten, den Status einer Aufgabe auf genau einen der Werte „offen“, „in Bearbeitung“ oder „erledigt“ zu setzen, unabhängig vom bisherigen Status (Groß-/Kleinschreibung beliebig, siehe Glossar „Erlaubter Wert“). Falls ein anderer Wert eingegeben wird, muss das System die Eingabe ablehnen und die erlaubten Werte anzeigen. | US-06 | UC-04 |
| **REQ-14** | Das System muss dem Nutzer alle Aufgaben als Tabelle mit den Spalten ID, Titel, Priorität, Frist und Status anzeigen. Ohne Sortierangabe muss die Tabelle aufsteigend nach ID geordnet sein. | US-07 | UC-05 |
| **REQ-15** | Falls keine Aufgaben gespeichert sind, muss das System beim Anzeigen die Meldung „Keine Aufgaben vorhanden.“ ausgeben. | US-07 | UC-05 |
| **REQ-16** | Das System muss dem Nutzer die Möglichkeit bieten, die angezeigte Liste nach Status, nach Priorität oder nach beiden gleichzeitig zu filtern. Bei Angabe beider Filter muss das System nur Aufgaben anzeigen, die **beide** Bedingungen erfüllen. | US-08 | UC-07 |
| **REQ-17** | Das System muss dem Nutzer die Möglichkeit bieten, die angezeigte Liste (a) nach Frist aufsteigend zu sortieren, wobei Aufgaben ohne Frist am Ende stehen, oder (b) nach Priorität in der Reihenfolge hoch, mittel, niedrig zu sortieren. Bei gleichem Sortierwert muss das System nach ID aufsteigend ordnen. Falls zusätzlich ein Filter nach REQ-16 angegeben ist, muss das System zuerst filtern und danach sortieren. | US-09 | UC-08 |
| **REQ-18** | Falls die Frist einer Aufgabe vor dem aktuellen Datum liegt und ihr Status nicht „erledigt“ ist, muss das System die Aufgabe in der Liste mit „ÜBERFÄLLIG“ kennzeichnen. | US-10 | UC-05 |
| **REQ-19** | Das System muss jede erfolgreiche Änderung (Anlegen, Bearbeiten, Löschen, Statuswechsel) sofort im Datenspeicher sichern. | US-11 | UC-01 bis UC-04 |
| **REQ-20** | Das System muss beim Start alle gespeicherten Aufgaben aus dem Datenspeicher laden. Falls noch kein Datenspeicher existiert, muss das System mit einer leeren Aufgabenliste starten. | US-11 | UC-01 bis UC-05, UC-09, UC-10 |
| **REQ-21** | Das System muss dem Nutzer die Möglichkeit bieten, eine einzelne Aufgabe über ihre ID mit allen Feldern (ID, Titel, Beschreibung, Priorität, Frist, Status) anzuzeigen. Fehlende Werte (keine Beschreibung, keine Frist) muss das System als „–“ anzeigen. Falls die Aufgabe überfällig ist, muss das System sie mit „ÜBERFÄLLIG“ kennzeichnen. | US-12 | UC-09 |
| **REQ-22** | Das System muss dem Nutzer die Möglichkeit bieten, alle Funktionen aus REQ-01 bis REQ-21 in einem Webbrowser zu nutzen. Kommandozeile und Weboberfläche müssen denselben Datenspeicher verwenden. *(neu durch CR-02)* | US-13 | UC-01 bis UC-09 |
| **REQ-23** | Das System muss in der Aufgabenliste der Weboberfläche jede überfällige und jede heute fällige Aufgabe rot und jede bald fällige Aufgabe gelb kennzeichnen. Erledigte Aufgaben muss das System mit einem grünen Haken kennzeichnen. Zusätzlich zur Farbe muss das System die Frist relativ zum aktuellen Datum als Text anzeigen: „seit 1 Tag“ bzw. „seit N Tagen“, „heute“, „morgen“, „in N Tagen“. *(neu durch CR-03)* | US-14 | UC-05 |
| **REQ-24** | Das System muss in der Weboberfläche über der Aufgabenliste die Anzahl der nicht erledigten, der fälligen und der bald fälligen Aufgaben sowie die Anzahl der erledigten von allen Aufgaben mit einem Fortschrittsbalken anzeigen. Die Zahlen müssen sich auf alle gespeicherten Aufgaben beziehen, unabhängig von Filtern. *(neu durch CR-03)* | US-14 | UC-05 |
| **REQ-25** | Falls mindestens eine Aufgabe fällig ist, muss das System beim Anzeigen der Aufgabenliste einen Erinnerungshinweis mit der Anzahl der überfälligen und der heute fälligen Aufgaben anzeigen, in der Weboberfläche über der Liste und in der Kommandozeile vor der Tabelle. *(neu durch CR-03)* | US-15 | UC-05, UC-10 |
| **REQ-26** | Das System muss dem Nutzer die Möglichkeit bieten, in der Weboberfläche Systembenachrichtigungen zu erlauben. Falls sie erlaubt sind und die Weboberfläche geöffnet ist, muss das System spätestens 15 Minuten nachdem eine Aufgabe fällig geworden ist, eine Systembenachrichtigung mit ihrem Titel anzeigen, für jede Aufgabe höchstens einmal pro Tag. *(neu durch CR-03)* | US-15 | UC-10 |
| **REQ-27** | Das System muss dem Nutzer die Möglichkeit bieten, mit dem Befehl `todo erinnern` die fälligen Aufgaben anzuzeigen und mit `todo erinnern --mail` eine E-Mail mit Titel, Art (überfällig oder heute fällig) und Frist jeder fälligen Aufgabe an den eingerichteten Empfänger zu senden. Falls keine Aufgabe fällig ist, darf das System keine E-Mail senden. *(neu durch CR-04)* | US-16 | UC-10 |
| **REQ-28** | Falls Mail-Einstellungen fehlen oder das Senden scheitert, muss das System eine Fehlermeldung mit der Ursache ausgeben, bei fehlenden Einstellungen mit den Namen der fehlenden Umgebungsvariablen. Das System muss E-Mails nur über eine verschlüsselte Verbindung senden und darf das Passwort in keiner Ausgabe anzeigen. *(neu durch CR-04)* | US-16 | UC-10 |

## Verfeinerung: User Story → detaillierte Anforderungen

| User Story | Verfeinert durch |
|---|---|
| US-01 Aufgabe anlegen | REQ-01, REQ-02, REQ-03, REQ-04, REQ-05, REQ-06 |
| US-02 Aufgabe bearbeiten | REQ-02, REQ-06, REQ-07, REQ-08 |
| US-03 Aufgabe löschen | REQ-08, REQ-09 |
| US-04 Priorität festlegen | REQ-10 |
| US-05 Frist setzen | REQ-11, REQ-12 |
| US-06 Status ändern | REQ-08, REQ-13 |
| US-07 Aufgaben anzeigen | REQ-14, REQ-15 |
| US-08 Aufgaben filtern | REQ-16 |
| US-09 Aufgaben sortieren | REQ-17 |
| US-10 Überfällige erkennen | REQ-18 |
| US-11 Dauerhaft speichern | REQ-19, REQ-20 |
| US-12 Aufgabe im Detail anzeigen | REQ-08, REQ-21 |
| US-13 Im Browser bedienen | REQ-22, NFR-05 |
| US-14 Dringende Aufgaben erkennen | REQ-23, REQ-24 |
| US-15 An fällige Aufgaben erinnert werden | REQ-25, REQ-26 |
| US-16 Per E-Mail erinnert werden | REQ-27, REQ-28 |
