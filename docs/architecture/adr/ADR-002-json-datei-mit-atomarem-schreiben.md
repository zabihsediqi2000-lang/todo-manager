# ADR-002: Lokale JSON-Datei mit atomarem Schreiben

| Feld | Inhalt |
|---|---|
| **Status** | Akzeptiert (07.12.2026) |
| **Entscheidungsebene** | Technologie-Stack (Datenhaltung) und Verteilungsstrategie |
| **Betrifft** | REQ-19, REQ-20, NFR-01, NFR-02, NFR-05, NFR-08, QS-2, QS-4 |

## Kontext

Aufgaben müssen dauerhaft gespeichert werden: sofort nach jeder Änderung (REQ-19) und beim Start wieder geladen (REQ-20). Zusätzlich gilt:

- **Wiederherstellbarkeit** (NFR-02, QS-2): Ein Abbruch während des Speicherns darf die Daten nicht beschädigen.
- **Vertraulichkeit** (NFR-05, QS-4): Die Daten bleiben auf dem Rechner, ohne Netzwerk.
- **Effizienz** (NFR-01): 1.000 Aufgaben in höchstens 1 s anzeigen.
- **Portabilität** (NFR-08): Lauffähig unter Windows 11 und Ubuntu 24.04.
- Die Datenmenge ist klein (Hunderte bis wenige Tausend Aufgaben) und es gibt nur einen Nutzer (A-01).

## Entscheidung

Die Aufgaben werden in **einer lokalen JSON-Datei** gespeichert. Gelesen und geschrieben wird mit dem Modul `json` der Standardbibliothek.

- **Pfad:** standardmäßig `~/.todo-manager/tasks.json`. Er lässt sich über die Umgebungsvariable `TODO_MANAGER_FILE` ändern (für Tests und für Nutzer, die einen anderen Ort wünschen).
- **Atomares Schreiben:** Der neue Stand wird zuerst vollständig in eine temporäre Datei im **selben Ordner** geschrieben (`flush` + `os.fsync`). Danach ersetzt `os.replace()` die alte Datei in einem einzigen Schritt. `os.replace` ist unter Windows und Linux atomar, wenn Quelle und Ziel im selben Dateisystem liegen.
- **Inhalt:** ein Objekt mit Formatversion, nächster freier ID und der Liste der Aufgaben. Datumswerte werden im Format ISO 8601 (`2026-12-18`) abgelegt.

```json
{
  "version": 1,
  "next_id": 3,
  "tasks": [
    {"id": 1, "title": "Einkaufen", "description": "", "priority": "mittel",
     "due": "2026-12-18", "status": "offen"}
  ]
}
```

**Begründung:** Eine JSON-Datei erfüllt alle Anforderungen mit den geringsten Mitteln. Sie braucht keine zusätzliche Bibliothek, ist für Menschen lesbar (das hilft beim Testen und bei der Fehlersuche) und läuft auf beiden Betriebssystemen. Das atomare Ersetzen ist die Taktik zu QS-2.

**Betrachtete Alternativen**

| Alternative | Vorteile | Warum verworfen |
|---|---|---|
| **SQLite** (`sqlite3`, Standardbibliothek) | Transaktionen eingebaut, gut für große Datenmengen und Abfragen | Für ≤ 1.000 Datensätze ohne komplexe Abfragen überdimensioniert; Schema und SQL kosten Zeit (RB-02); die Datei ist nicht direkt lesbar. Bleibt dank Repository später möglich (QS-3). |
| **CSV-Datei** | sehr einfach, in Tabellenprogrammen lesbar | Kein Platz für die nächste freie ID; Zeilenumbrüche und Kommas in der Beschreibung brauchen Sonderbehandlung; keine Datentypen |
| **Server- oder Cloud-Datenbank** | Synchronisation über Geräte | Verletzt NFR-05 und RB-06; Synchronisation ist ausdrücklich „Won't“ |
| **JSON ohne atomares Schreiben** (Datei direkt überschreiben) | noch einfacher | Ein Abbruch mitten im Schreiben hinterlässt eine halbe, unlesbare Datei; verletzt NFR-02 |

## Konsequenzen

**Positiv**

- + Keine zusätzlichen Abhängigkeiten; läuft überall, wo Python 3.12 läuft (NFR-08, RB-01).
- + Abbruch beim Speichern lässt immer einen vollständigen Stand zurück: den alten oder den neuen (NFR-02).
- + Keine Netzwerkverbindung (NFR-05); die Verteilung ist trivial: ein Programm, eine Datei.
- + Die Datei ist lesbar; Testdaten lassen sich von Hand anlegen.

**Negativ**

- − Bei jeder Änderung wird die **ganze** Datei neu geschrieben. Bei sehr vielen Aufgaben (deutlich über 10.000) würde das spürbar langsam. Für NFR-01 (1.000 Aufgaben) ist das unkritisch; der Nachweis erfolgt mit einem Lasttest.
- − **Keine Sperre bei gleichzeitigem Zugriff:** Bei zwei Programmen gleichzeitig gewinnt der letzte Schreiber (A-01, siehe Prozesssicht).
- − Die Datei ist **unverschlüsselt**. Wer Zugriff auf das Benutzerkonto hat, kann sie lesen. Der Schutz beruht auf den Dateirechten des Betriebssystems.
- − Wird die Datei von Hand fehlerhaft bearbeitet, kann sie nicht geladen werden. Das Programm meldet dann einen Fehler und überschreibt die Datei nicht.
