# 1 Architekturtreiber und Attribute-Driven Design

## 1.1 Architekturtreiber

Qualitätsanforderungen bestimmen maßgeblich, wie die Architektur aussehen muss, und heißen deshalb **Architekturtreiber** (Kursbuch, Kap. 3.2). Die Qualitätsanforderungen aus [`docs/requirements/06-nichtfunktionale-anforderungen.md`](../requirements/06-nichtfunktionale-anforderungen.md) werden hier den Merkmalen der **ISO/IEC 25010** zugeordnet.

| NFR | Merkmal (ISO/IEC 25010) | Teilmerkmal | Priorität | Treiber für die Architektur? |
|---|---|---|---|---|
| NFR-01 | Effizienz | Zeitverhalten | Should | gering – 1.000 Aufgaben sind eine kleine Datenmenge |
| NFR-02 | Zuverlässigkeit | Wiederherstellbarkeit | Must | **ja** – bestimmt die Art des Speicherns |
| NFR-03 | Usability | Erlernbarkeit | Should | mittel – bestimmt die Gestaltung der Weboberfläche und der Kommandozeile |
| NFR-04 | Usability | Schutz vor Fehlbedienung | Must | mittel – bestimmt, wo validiert wird |
| NFR-05 | Sicherheit | Vertraulichkeit | Must | **ja** – schließt Cloud und Verbindungen zu anderen Rechnern aus; ein Webserver darf nur lokal erreichbar sein (CR-02) |
| NFR-06 | Wartbarkeit | Testbarkeit | Must | **ja** – bestimmt die Zerlegung in Module |
| NFR-07 | Wartbarkeit | Analysierbarkeit | Must | gering – Werkzeugfrage |
| NFR-08 | Portabilität | Anpassbarkeit | Could | mittel – bestimmt Technologiewahl |

Dazu kommen die Randbedingungen **RB-01** (Python 3.12), **RB-02** (Termin 18.12.2026), **RB-03** (eine Person), **RB-05** (Bedienung im Browser und über die Kommandozeile, geändert durch CR-02) und **RB-06** (keine kostenpflichtigen Dienste) sowie die Annahme **A-01** (ein Nutzer pro Rechner).

**Wichtigste Treiber:** Testbarkeit (NFR-06), Wiederherstellbarkeit (NFR-02) und Vertraulichkeit (NFR-05). Effizienz spielt bei dieser Datenmenge kaum eine Rolle.

## 1.2 Attribute-Driven Design (ADD)

Die Architektur wird mit den acht Schritten des Attribute-Driven Design hergeleitet (Kursbuch, Kap. 3.6). Wichtig ist die Kette **Szenario → Taktik → Muster**: Der Architekturstil wird nicht vorab gewählt, sondern folgt aus den Taktiken.

### Schritt 1 – Modul wählen

Das System ist klein. Zerlegt wird daher direkt das **Gesamtsystem „To-do-Manager“**.

### Schritt 2 – Qualitätsszenarien mit Metrik

| ID | Merkmal | Szenario (Stimulus) | Metrik |
|---|---|---|---|
| **QS-1** | Testbarkeit (NFR-06) | Der Entwickler ändert die Sortierregel und will die Kernlogik prüfen. | Die Unit-Tests der Kernlogik laufen **ohne Terminal-Eingaben, ohne echte Datei und ohne echtes Datum** in unter 5 s durch; Zeilenabdeckung der Kernlogik ≥ 80 %. |
| **QS-2** | Wiederherstellbarkeit (NFR-02) | Das Programm wird **während des Speicherns** abgebrochen (Absturz, Strg+C, Stromausfall). | Beim nächsten Start ist der letzte vollständig gespeicherte Stand lesbar; 0 beschädigte Datendateien. |
| **QS-3** | Änderbarkeit / Austauschbarkeit | Das Speicherformat soll später von einer JSON-Datei auf eine SQLite-Datenbank umgestellt werden. | Geändert werden nur Dateien der Datenzugriffsschicht; **0 Änderungen** an Geschäftslogik und Präsentation (CLI, Web). |
| **QS-4** | Vertraulichkeit (NFR-05) | Ein Nutzer legt private Aufgaben an. | 0 Verbindungen zu anderen Rechnern während der gesamten Nutzung, außer beim ausdrücklichen Aufruf `todo erinnern --mail` (verschlüsselt zum Mailserver des Nutzers, geändert durch CR-04); der Webserver lauscht nur auf `127.0.0.1` und lehnt Anfragen fremder Webseiten ab (geändert durch CR-02). |

### Schritt 3 – Taktiken wählen

| Szenario | Taktik | Kategorie |
|---|---|---|
| QS-1 | **Zuständigkeiten trennen** (Separation of Concerns): Ein-/Ausgabe, Geschäftsregeln und Speicherung in getrennten Modulen | Kopplung reduzieren, Kohäsion erhöhen |
| QS-1 | **Abhängigkeiten über Schnittstellen** einbinden (Dependency Injection): Speicher und Uhr werden der Logik übergeben und sind im Test durch Attrappen ersetzbar | Testbarkeit: Schnittstellen kapseln |
| QS-2 | **Atomares Schreiben:** erst in eine temporäre Datei schreiben, dann in einem Schritt umbenennen | Wiederherstellbarkeit: Zustand bewahren |
| QS-3 | **Datenzugriff hinter einer Schnittstelle kapseln** (Repository) | Kopplung reduzieren |
| QS-4 | **Lokale Datenhaltung**, kein entfernter Server; der Webserver der Weboberfläche nur an der Loopback-Adresse (CR-02, ADR-006) | Vertraulichkeit: Angriffsfläche vermeiden |

### Schritt 4 – Architekturmuster wählen

Die Taktiken „Zuständigkeiten trennen“ und „Datenzugriff kapseln“ führen direkt zur **Schichtenarchitektur** mit drei Schichten (Präsentation, Geschäftslogik, Datenzugriff). Die Taktik „Abhängigkeiten über Schnittstellen“ ergänzt sie um das **Repository-Muster** mit Abhängigkeitsumkehr. Die lokale Datenhaltung (QS-4) passt zu einem einzelnen Prozess ohne Verbindung zu anderen Rechnern.
→ Entscheidung und Alternativen: [02-architekturstil.md](02-architekturstil.md), [ADR-001](adr/ADR-001-schichtenarchitektur.md), [ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md)

### Schritt 5 – Module instanziieren und Verantwortlichkeiten zuweisen

| Modul | Schicht | Verantwortlichkeit |
|---|---|---|
| **CLI** | Präsentation | Befehle und Eingaben einlesen, Texte in Datentypen umwandeln, Ergebnisse und Fehlermeldungen ausgeben, Löschbestätigung abfragen |
| **Web** *(CR-02)* | Präsentation | HTTP-Anfragen des Browsers annehmen, Formularwerte in Datentypen umwandeln, HTML-Seiten erzeugen, Löschrückfrage als eigene Seite |
| **TaskService** | Geschäftslogik | Abläufe der Use Cases: ID-Vergabe, Standardwerte, Filtern, Sortieren, Überfällig-Prüfung anstoßen |
| **Domain** | Geschäftslogik | Fachbegriffe als Datentypen: Aufgabe (`Task`), Priorität (`Priority`), Status (`Status`); Regeln einer gültigen Aufgabe |
| **JsonTaskRepository** | Datenzugriff | Aufgaben aus der JSON-Datei laden und atomar speichern |
| **SystemClock** | Datenzugriff / Infrastruktur | Aktuelles Datum der Systemuhr liefern |

### Schritt 6 – Schnittstellen definieren

Siehe [03-komponenten-und-schnittstellen.md](03-komponenten-und-schnittstellen.md#32-schnittstellen): `ITaskService`, `ITaskRepository`, `IClock`.

### Schritt 7 – Use Cases prüfen

| Use Case | Durchlauf durch die Architektur | Szenario erfüllt? |
|---|---|---|
| **UC-01 Aufgabe anlegen** | CLI liest Titel/Priorität/Frist und wandelt sie in Datentypen um → `TaskService.create_task()` vergibt ID und Standardwerte (REQ-03, REQ-05) und erzeugt die `Task`, die Titel und Beschreibung prüft (REQ-02, REQ-06) → `ITaskRepository.save()` schreibt atomar (REQ-19) → CLI zeigt die ID (REQ-04). | QS-1 ✓ (Service ohne CLI und Datei testbar), QS-2 ✓ (atomares Speichern) |
| **UC-05 Aufgaben anzeigen** | CLI liest Filter/Sortierung → `TaskService.list_tasks()` lädt über das Repository, filtert, sortiert und markiert überfällige Aufgaben mit dem Datum von `IClock` (REQ-16 bis REQ-18) → CLI formatiert die Tabelle (REQ-14, REQ-15). | QS-1 ✓ (Datum im Test frei wählbar, z. B. 10.12.2026 für AK-10.1) |
| **UC-01 im Browser** *(CR-02)* | Web nimmt das Formular an und wandelt die Werte um → **derselbe** Aufruf `TaskService.create_task()` wie oben → Web leitet auf die Liste weiter und meldet die ID (Post/Redirect/Get). | QS-1 ✓, QS-2 ✓, QS-4 ✓ (nur `127.0.0.1`) |
| **Fehlerfall UC-02** (unbekannte ID) | `TaskService` meldet „nicht gefunden“ als Fehler → CLI bzw. Web gibt die Meldung nach REQ-08 aus; nichts wird gespeichert. | NFR-04 ✓ |

### Schritt 8 – Nächstes Modul

Das System hat keine weiteren qualitätskritischen Teilsysteme. Die nächste Verfeinerung ist der **Detailentwurf** der Module (Klassen, Sequenzen, Datenmodell) in [`docs/design/`](../design/).
