# Detailentwurf

Der Detailentwurf verfeinert die [Architektur](../architecture/) auf die Ebene von Klassen (Meilenstein v0.2). Grundlage sind Kursbuch Kap. 4 und der Foliensatz „Softwaredesign“.

| Datei | Inhalt | Projektaufgabe Abschnitt 3 |
|---|---|---|
| [01-klassendiagramm.md](01-klassendiagramm.md) | UML-Klassendiagramm, Ausnahmen, Beschreibung jeder Klasse und Operation, Befehle der Kommandozeile, Zuordnung zu Dateien | Klassendiagramm der zentralen Klassen |
| [02-sequenzdiagramme.md](02-sequenzdiagramme.md) | Sequenzdiagramme zu UC-01 (Anlegen), UC-05 (Anzeigen mit Filter/Sortierung), UC-03 (Löschen) und zum atomaren Speichern | mind. zwei zentrale Use Cases |
| [03-datenmodell.md](03-datenmodell.md) | ER-Sicht, Schema der JSON-Datei, Beispiel, Regeln für Lesen und Schreiben | Datenmodell |
| [04-entwurfsprinzipien-und-muster.md](04-entwurfsprinzipien-und-muster.md) | Designprinzipien, SOLID, bewusst Weggelassenes (KISS), Muster Repository/DI/Strategy/Test Double, Selbstbewertung | Entwurfsprinzipien und Entwurfsmuster |

## Offene Punkte

| Punkt | Stand |
|---|---|
| Die **Beschreibung** einer Aufgabe (REQ-06) wird gespeichert, aber in keiner Anforderung angezeigt: Die Tabelle nach REQ-14 hat keine Spalte dafür. | Lücke in den Anforderungen; Entscheidung steht aus, ob ein Befehl zum Anzeigen einer einzelnen Aufgabe ergänzt wird. |
