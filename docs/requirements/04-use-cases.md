# 4 Use Cases

Modellierung nach Kursbuch, Kap. 2.5.4 (Use-Case-Diagramm, Aktivitätsdiagramm) und Kap. 2.5.5 (Use-Case-Vorlagen).

## 4.1 Use-Case-Diagramm

```mermaid
flowchart LR
    Nutzer(["🧍 Nutzer<br/>(primärer Akteur)"])
    Speicher[["🗄 Datenspeicher<br/>(sekundärer Akteur)"]]
    Mailserver[["✉ Mailserver<br/>(sekundärer Akteur, CR-04)"]]

    subgraph System["To-do-Manager"]
        UC01(["UC-01 Aufgabe anlegen"])
        UC02(["UC-02 Aufgabe bearbeiten"])
        UC03(["UC-03 Aufgabe löschen"])
        UC04(["UC-04 Status ändern"])
        UC05(["UC-05 Aufgaben anzeigen"])
        UC06(["UC-06 Aufgabe auswählen"])
        UC07(["UC-07 Aufgaben filtern"])
        UC08(["UC-08 Aufgaben sortieren"])
        UC09(["UC-09 Aufgabe im Detail anzeigen"])
        UC10(["UC-10 An fällige Aufgaben erinnern"])
    end

    Nutzer --- UC01
    Nutzer --- UC02
    Nutzer --- UC03
    Nutzer --- UC04
    Nutzer --- UC05
    Nutzer --- UC09
    Nutzer --- UC10

    UC02 -. "«include»" .-> UC06
    UC03 -. "«include»" .-> UC06
    UC04 -. "«include»" .-> UC06
    UC09 -. "«include»" .-> UC06
    UC07 -. "«extend»" .-> UC05
    UC08 -. "«extend»" .-> UC05

    UC01 --- Speicher
    UC02 --- Speicher
    UC03 --- Speicher
    UC04 --- Speicher
    UC05 --- Speicher
    UC09 --- Speicher
    UC10 --- Speicher
    UC10 --- Mailserver
```

**Erläuterung der Beziehungen**

- **Assoziation** (durchgezogene Linie): Der **Nutzer** interagiert mit UC-01 bis UC-05, UC-09 und UC-10. Der **Mailserver** des Nutzers ist seit CR-04 ein weiterer sekundärer Akteur von UC-10: Er nimmt die Erinnerungs-E-Mail entgegen. Der **Datenspeicher** (Dateisystem des Rechners) ist ein **sekundärer Akteur**: Er stellt dem System einen Dienst bereit (Lesen/Schreiben), ist aber kein Nutzer.
- **«include»** (Pflicht): Bearbeiten, Löschen, Status ändern und Detailanzeige **enthalten immer** „Aufgabe auswählen“, denn ohne Auswahl einer bestehenden Aufgabe (per ID) ist keiner dieser Use Cases möglich.
- **«extend»** (optional): Filtern und Sortieren **erweitern** „Aufgaben anzeigen“ nur dann, wenn der Nutzer einen Filter bzw. eine Sortierung angibt. Erweiterungspunkt: „Liste ausgeben“ in UC-05.
- Priorität und Frist werden beim Anlegen (UC-01) oder Bearbeiten (UC-02) gesetzt und sind daher keine eigenen Use Cases.

## 4.2 Use-Case-Vorlagen

### UC-01 Aufgabe anlegen

| Attribut | Wert |
|---|---|
| **Name / ID** | Aufgabe anlegen / UC-01 |
| **Beschreibung** | Der Nutzer legt eine neue Aufgabe mit Titel und optional Beschreibung, Priorität und Frist an. |
| **Akteure** | Nutzer (primär), Datenspeicher (sekundär) |
| **Priorität** | hoch (Must) |
| **Häufigkeit** | hoch (mehrmals täglich) |
| **Auslöser** | Der Nutzer ruft den Befehl zum Anlegen einer Aufgabe auf. |
| **Vorbedingungen** | Das Programm ist gestartet. |
| **Nachbedingungen** | Die Aufgabe ist mit eindeutiger ID gespeichert; Status ist „offen“. |
| **Hauptszenario** | 1. Nutzer gibt Titel und optional Beschreibung, Priorität und Frist ein. 2. System prüft die Eingaben. 3. System vergibt eine neue ID und setzt fehlende Werte auf Standardwerte (Priorität „mittel“, Status „offen“). 4. System speichert die Aufgabe im Datenspeicher. 5. System bestätigt das Anlegen mit der neuen ID. |
| **Alternativszenarien** | 2a. Titel ist (nach Entfernen der Leerzeichen am Anfang und Ende) leer oder länger als 100 Zeichen: System zeigt Fehlermeldung, kein Speichern, Ende. 2b. Priorität ist kein erlaubter Wert: System nennt die erlaubten Werte, kein Speichern, Ende. 2c. Frist ist kein gültiges Datum im Format TT.MM.JJJJ: System zeigt Fehlermeldung mit Beispiel, kein Speichern, Ende. 2d. Beschreibung ist länger als 500 Zeichen: System nennt die Höchstlänge, kein Speichern, Ende. 4a. Speichern schlägt fehl: System zeigt Fehlermeldung; der bisherige Datenstand bleibt erhalten. |
| **Annahmen** | A-01 (ein Nutzer pro Rechner) |
| **Anforderungen** | REQ-01 bis REQ-06, REQ-10, REQ-11, REQ-12, REQ-19 |

### UC-02 Aufgabe bearbeiten

| Attribut | Wert |
|---|---|
| **Name / ID** | Aufgabe bearbeiten / UC-02 |
| **Beschreibung** | Der Nutzer ändert Titel, Beschreibung, Priorität oder Frist einer bestehenden Aufgabe. |
| **Akteure** | Nutzer (primär), Datenspeicher (sekundär) |
| **Priorität** | hoch (Must) |
| **Häufigkeit** | mittel (einige Male pro Woche) |
| **Auslöser** | Der Nutzer ruft den Befehl zum Bearbeiten mit einer Aufgaben-ID auf. |
| **Vorbedingungen** | Das Programm ist gestartet. |
| **Nachbedingungen** | Die geänderten Felder sind gespeichert; nicht geänderte Felder sind unverändert. |
| **Hauptszenario** | 1. Nutzer wählt die Aufgabe per ID aus (**include** UC-06). 2. Nutzer gibt die neuen Werte für die zu ändernden Felder ein. 3. System prüft die Eingaben. 4. System übernimmt die Änderungen und speichert. 5. System bestätigt die Änderung. |
| **Alternativszenarien** | 1a. Keine Aufgabe mit dieser ID: siehe UC-06, Ende. 3a. Eine Eingabe ist ungültig (wie UC-01, 2a–2d): Fehlermeldung, keine Änderung, Ende. |
| **Includes** | UC-06 Aufgabe auswählen |
| **Anforderungen** | REQ-02, REQ-06, REQ-07, REQ-08, REQ-10, REQ-11, REQ-12, REQ-19 |

### UC-03 Aufgabe löschen

| Attribut | Wert |
|---|---|
| **Name / ID** | Aufgabe löschen / UC-03 |
| **Beschreibung** | Der Nutzer entfernt eine Aufgabe dauerhaft. |
| **Akteure** | Nutzer (primär), Datenspeicher (sekundär) |
| **Priorität** | hoch (Must) |
| **Häufigkeit** | mittel (einige Male pro Woche) |
| **Auslöser** | Der Nutzer ruft den Befehl zum Löschen mit einer Aufgaben-ID auf. |
| **Vorbedingungen** | Das Programm ist gestartet. |
| **Nachbedingungen** | Die Aufgabe ist aus dem Datenspeicher entfernt. |
| **Hauptszenario** | 1. Nutzer wählt die Aufgabe per ID aus (**include** UC-06). 2. System zeigt den Titel und fragt nach Bestätigung. 3. Nutzer bestätigt mit „j“. 4. System löscht die Aufgabe und speichert. 5. System bestätigt das Löschen. |
| **Alternativszenarien** | 1a. Keine Aufgabe mit dieser ID: siehe UC-06, Ende. 3a. Nutzer gibt etwas anderes als „j“ ein: Löschen wird abgebrochen, Aufgabe bleibt unverändert, Ende. |
| **Includes** | UC-06 Aufgabe auswählen |
| **Anforderungen** | REQ-08, REQ-09, REQ-19 |

### UC-04 Status ändern

| Attribut | Wert |
|---|---|
| **Name / ID** | Status ändern / UC-04 |
| **Beschreibung** | Der Nutzer setzt den Status einer Aufgabe auf „offen“, „in Bearbeitung“ oder „erledigt“. |
| **Akteure** | Nutzer (primär), Datenspeicher (sekundär) |
| **Priorität** | hoch (Must) |
| **Häufigkeit** | hoch |
| **Auslöser** | Der Nutzer ruft den Befehl zum Statuswechsel mit ID und neuem Status auf. |
| **Vorbedingungen** | Das Programm ist gestartet. |
| **Nachbedingungen** | Der neue Status ist gespeichert. |
| **Hauptszenario** | 1. Nutzer wählt die Aufgabe per ID aus (**include** UC-06). 2. Nutzer gibt den neuen Status ein. 3. System prüft den Status. 4. System speichert den neuen Status. 5. System bestätigt die Änderung. |
| **Alternativszenarien** | 1a. Keine Aufgabe mit dieser ID: siehe UC-06, Ende. 3a. Status ist kein erlaubter Wert: System nennt die erlaubten Werte, keine Änderung, Ende. |
| **Includes** | UC-06 Aufgabe auswählen |
| **Anforderungen** | REQ-08, REQ-13, REQ-19 |

### UC-05 Aufgaben anzeigen

| Attribut | Wert |
|---|---|
| **Name / ID** | Aufgaben anzeigen / UC-05 |
| **Beschreibung** | Das System zeigt die Aufgaben als Tabelle an, optional gefiltert und sortiert. |
| **Akteure** | Nutzer (primär), Datenspeicher (sekundär) |
| **Priorität** | hoch (Must) |
| **Häufigkeit** | hoch (mehrmals täglich) |
| **Auslöser** | Der Nutzer ruft den Befehl zum Anzeigen der Liste auf. |
| **Vorbedingungen** | Das Programm ist gestartet. |
| **Nachbedingungen** | Keine Änderung der Daten. |
| **Hauptszenario** | 1. Nutzer ruft die Liste auf. 2. System lädt alle Aufgaben aus dem Datenspeicher. 3. System kennzeichnet überfällige Aufgaben; in der Weboberfläche zusätzlich heute und bald fällige Aufgaben farbig, erledigte mit Haken, darüber Kennzahlen (CR-03). 4. System gibt die Liste mit ID, Titel, Priorität, Frist und Status aus (**Erweiterungspunkt „Liste ausgeben“**). |
| **Alternativszenarien** | 2a. Es gibt keine Aufgaben: System zeigt „Keine Aufgaben vorhanden.“, Ende. |
| **Extensions** | Bei Erweiterungspunkt „Liste ausgeben“: UC-07 (falls Filter angegeben), UC-08 (falls Sortierung angegeben) |
| **Anforderungen** | REQ-14, REQ-15, REQ-18, REQ-20, REQ-23, REQ-24, REQ-25 |

### UC-09 Aufgabe im Detail anzeigen

| Attribut | Wert |
|---|---|
| **Name / ID** | Aufgabe im Detail anzeigen / UC-09 |
| **Beschreibung** | Das System zeigt alle Felder einer einzelnen Aufgabe an, auch die Beschreibung, die in der Liste nicht erscheint. |
| **Akteure** | Nutzer (primär), Datenspeicher (sekundär) |
| **Priorität** | niedrig (Could) |
| **Häufigkeit** | niedrig (bei Bedarf) |
| **Auslöser** | Der Nutzer ruft den Befehl zur Detailanzeige mit einer Aufgaben-ID auf. |
| **Vorbedingungen** | Das Programm ist gestartet. |
| **Nachbedingungen** | Keine Änderung der Daten. |
| **Hauptszenario** | 1. Nutzer wählt die Aufgabe per ID aus (**include** UC-06). 2. System gibt ID, Titel, Beschreibung, Priorität, Frist und Status aus; fehlende Werte als „–“, eine überfällige Aufgabe mit „ÜBERFÄLLIG“. |
| **Alternativszenarien** | 1a. Keine Aufgabe mit dieser ID: siehe UC-06, Ende. |
| **Includes** | UC-06 Aufgabe auswählen |
| **Anforderungen** | REQ-08, REQ-21 |

### UC-10 An fällige Aufgaben erinnern *(neu durch CR-03)*

| Attribut | Wert |
|---|---|
| **Name / ID** | An fällige Aufgaben erinnern / UC-10 |
| **Beschreibung** | Das System weist den Nutzer auf überfällige und heute fällige Aufgaben hin: als Hinweis in der Oberfläche, wenn erlaubt als Systembenachrichtigung und auf Aufruf per E-Mail (CR-04). |
| **Akteure** | Nutzer (primär), Datenspeicher (sekundär), Mailserver (sekundär, nur E-Mail) |
| **Priorität** | mittel (Should; Systembenachrichtigung und E-Mail Could) |
| **Häufigkeit** | hoch (bei jedem Aufruf der Liste; Benachrichtigung höchstens einmal pro Tag und Aufgabe) |
| **Auslöser** | Der Nutzer ruft die Liste auf (Hinweis), die Weboberfläche ist geöffnet und die regelmäßige Prüfung läuft (Benachrichtigung), oder der Nutzer bzw. die von ihm eingerichtete Aufgabenplanung ruft `todo erinnern --mail` auf (E-Mail). |
| **Vorbedingungen** | Das Programm ist gestartet. Für die Benachrichtigung: Weboberfläche geöffnet, Benachrichtigungen im Browser erlaubt. |
| **Nachbedingungen** | Keine Änderung der Daten. |
| **Hauptszenario** | 1. System lädt die Aufgaben und bestimmt mit dem aktuellen Datum die fälligen Aufgaben. 2. System zeigt den Hinweis mit der Anzahl überfälliger und heute fälliger Aufgaben. 3. Sind Benachrichtigungen erlaubt, zeigt das System für jede fällige Aufgabe, an die es heute noch nicht erinnert hat, eine Systembenachrichtigung mit ihrem Titel. |
| **Alternativszenarien** | 1a. Keine Aufgabe ist fällig: kein Hinweis, keine Benachrichtigung, keine E-Mail, Ende. 3a. Benachrichtigungen nicht erlaubt oder JavaScript abgeschaltet: nur der Hinweis aus Schritt 2, Ende. 3b. Aufruf mit `--mail`: System sendet über den Mailserver eine E-Mail mit allen fälligen Aufgaben und meldet den Empfänger. 3b1. Mail-Einstellungen unvollständig oder Mailserver lehnt ab: Fehlermeldung mit Ursache, keine E-Mail, Ende. |
| **Anforderungen** | REQ-25, REQ-26, REQ-27, REQ-28 |

### UC-06 bis UC-08 (Kurzform)

| ID | Name | Beschreibung | Anforderungen |
|---|---|---|---|
| UC-06 | Aufgabe auswählen | Das System sucht die Aufgabe zur eingegebenen ID. **Alternativ:** Gibt es keine Aufgabe mit dieser ID, zeigt das System „Aufgabe mit ID … nicht gefunden.“ und bricht den aufrufenden Use Case ab. | REQ-08 |
| UC-07 | Aufgaben filtern | Erweitert UC-05: Das System zeigt nur Aufgaben, die dem angegebenen Status und/oder der angegebenen Priorität entsprechen. | REQ-16 |
| UC-08 | Aufgaben sortieren | Erweitert UC-05: Das System sortiert die Liste nach Frist oder nach Priorität. Sind Filter und Sortierung angegeben, wird zuerst gefiltert (UC-07), dann sortiert. | REQ-17 |

## 4.3 Aktivitätsdiagramm: UC-01 Aufgabe anlegen

Notation nach Kursbuch, Kap. 2.5.4: Start- und Endknoten, Aktionen (abgerundet), Entscheidungsknoten (Raute), Swimlanes für Verantwortlichkeiten.

```mermaid
flowchart TD
    subgraph N["Nutzer"]
        S((Start)) --> A1(Titel und optionale Angaben eingeben)
    end
    subgraph SY["To-do-Manager"]
        A1 --> D1{Priorität und Frist<br/>gültig?}
        D1 -- nein --> F1(Fehlermeldung mit erlaubten<br/>Werten bzw. Beispiel anzeigen)
        D1 -- ja --> D2{Titel 1–100 Zeichen und<br/>Beschreibung ≤ 500 Zeichen?}
        D2 -- nein --> F2(Fehlermeldung anzeigen)
        D2 -- ja --> A2(Neue ID vergeben,<br/>Standardwerte setzen)
        A2 --> A3(Aufgabe speichern)
        A3 --> D3{Speichern<br/>erfolgreich?}
        D3 -- nein --> F3(Fehlermeldung anzeigen,<br/>alter Datenstand bleibt)
        D3 -- ja --> A4(Bestätigung mit ID anzeigen)
    end
    F1 --> E((Ende))
    F2 --> E
    F3 --> E
    A4 --> E
```
