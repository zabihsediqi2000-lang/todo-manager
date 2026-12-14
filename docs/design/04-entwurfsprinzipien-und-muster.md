# 4 Entwurfsprinzipien und Entwurfsmuster

## 1 Designprinzipien

Die sechs Designprinzipien aus Kursbuch Kap. 4 und wo sie im Entwurf konkret umgesetzt sind:

| Prinzip | Umsetzung im Entwurf | Beleg |
|---|---|---|
| **Modularität** | Module mit je einer klaren Aufgabe, ein Modul je Komponente der Architektur; die Komponente Web hat zwei (Ablauf `web.py`, Seiten `web_views.py`) | [Zuordnung 1.4](01-klassendiagramm.md#14-zuordnung-klassen--komponenten--dateien) |
| **Abstraktion** | Der `TaskService` kennt nur „etwas, das laden und speichern kann“ (`ITaskRepository`) und „etwas, das das Datum kennt“ (`IClock`), nicht Datei oder Systemuhr | `service.py` |
| **Separation of Concerns** | Ein-/Ausgabe (CLI, Web), Regeln (Service, Domain) und Speicherung (Repository) sind getrennt. Die Löschbestätigung ist Dialog und liegt deshalb in der Präsentation (CLI: „j“, Web: Rückfrageseite), nicht im Service. Im Web ist zusätzlich HTTP (`Handler`) von den Use Cases (`WebInterface`) getrennt. | [sd Löschen](02-sequenzdiagramme.md#23-sd-aufgabe-löschen-uc-03) |
| **Information Hiding** | `TaskCollection` verbirgt ihre interne Speicherform (`_tasks` als Dictionary) und den Zähler (`_next_id`); von außen gibt es nur Operationen wie `issue_id()` oder `get()`. Niemand kann eine ID „von Hand“ vergeben. `Task` ist unveränderlich (`frozen`) und prüft seine Invarianten selbst: Die Attribute sind lesbar, aber nicht änderbar, und ein ungültiges `Task`-Objekt kann nicht entstehen. Das Dateiformat kennt nur das Repository. | `model.py`, `repository.py` |
| **Hohe Kohäsion, geringe Kopplung** | Jede Klasse enthält nur, was zu ihrer Aufgabe gehört (z. B. alle Regeln zur ID-Vergabe in `TaskCollection`). Gekoppelt wird nur über kleine Schnittstellen; `service.py` importiert weder `repository.py` noch `clock.py`. | Abhängigkeitsrichtung in 1.4 |
| **DRY** | Jede Regel steht genau einmal: die Regeln einer gültigen Aufgabe (Titel, Beschreibung) im Konstruktor von `Task`. Sie gelten für Eingaben **und** für das Laden der Datei. „Überfällig“ steht in `Task.is_overdue`, die Suche nach einer ID in `TaskCollection.get`, die erlaubten Werte in den Aufzählungen `Priority`/`Status` (daraus entstehen auch die Fehlermeldungen), die Höchstlängen als Konstanten (für Prüfung **und** Hilfetext). | `model.py` |

## 2 SOLID

| Prinzip | Umsetzung | Grenze / ehrliche Einschätzung |
|---|---|---|
| **SRP** – eine Klasse, ein Grund zur Änderung | `TaskService` ändert sich nur bei neuen Geschäftsregeln, `JsonTaskRepository` nur bei Änderungen am Dateiformat, `CommandLineInterface` nur bei Änderungen an der Bedienung im Terminal, `WebInterface` nur bei neuen Seiten oder Abläufen im Browser, `web_views` nur bei Änderungen an der Darstellung. | Die CLI hat drei verwandte Aufgaben (Befehle lesen, Dialog, Tabelle formatieren). Alle gehören zur Präsentation. Wird die Tabellenausgabe komplexer, wird sie in eine eigene Klasse `TableFormatter` ausgelagert (siehe Selbstbewertung). |
| **OCP** – offen für Erweiterung, geschlossen für Änderung | Eine neue Speicherart (z. B. `SqliteTaskRepository`) ist eine **neue** Klasse, die `ITaskRepository` erfüllt. `TaskService` bleibt unverändert (QS-3). **Bei CR-02 tatsächlich eingetreten:** Die Weboberfläche kam als neue Komponente hinzu, ohne eine bestehende Quelldatei zu ändern ([Architektur 2.5](../architecture/02-architekturstil.md#25-bewährung-bei-der-änderung-cr-02)). | Ein neues Sortierkriterium erfordert einen neuen Eintrag in `SortKey` und in der Sortiertabelle, also eine kleine Änderung. Das ist bei zwei Kriterien bewusst einfacher als eine Klassenhierarchie (KISS). |
| **LSP** – Unterklassen/Implementierungen sind austauschbar | Jede Implementierung von `ITaskRepository` muss denselben Vertrag erfüllen (leere Sammlung bei fehlenden Daten, `save` alles-oder-nichts). Deshalb laufen dieselben Vertragstests gegen `JsonTaskRepository` **und** `InMemoryTaskRepository`. | – |
| **ISP** – kleine, spezifische Schnittstellen | `ITaskRepository` hat zwei Operationen, `IClock` eine. Der Service hängt von keiner Operation ab, die er nicht nutzt. | – |
| **DIP** – Abhängigkeit von Abstraktionen | `TaskService` hängt von `ITaskRepository` und `IClock` ab, nicht von `JsonTaskRepository` und `SystemClock`. Die konkreten Objekte setzt nur `main()` zusammen. Das entspricht dem Schalter-und-Lampe-Beispiel der Vorlesung: Service = Schalter, `ITaskRepository` = `ISwitchable`. | – |

## 3 KISS und YAGNI: bewusst weggelassen

Ein Entwurf wird nicht besser, je mehr Abstraktion er hat (Folie „DRY vermeidet Redundanz – KISS verhindert Über-Abstraktion“). Folgendes wurde **bewusst nicht** eingebaut:

| Weggelassen | Begründung |
|---|---|
| eigenes `Protocol` für `ITaskService` | Es gibt nur **eine** Implementierung, und auch die Tests von CLI und Web können den echten `TaskService` mit `InMemoryTaskRepository` verwenden. Ein Interface ist nur dort sinnvoll, wo es Varianten oder Austauschbedarf gibt (vgl. Musterlösung Übungsblatt 4, Aufgabe 2c). Bei Repository und Uhr gibt es diese Varianten (Datei/Test, Systemuhr/feste Uhr). |
| Fabrikklassen (Factory) | Objekte werden an genau einer Stelle (`main()`) mit einer Zeile erzeugt. |
| Web-Framework (Flask, Django) | `http.server` aus der Standardbibliothek reicht für sieben Seiten eines Nutzers; keine zusätzliche Abhängigkeit ([ADR-006](../architecture/adr/ADR-006-weboberflaeche-mit-http-server.md)) |
| JavaScript im Browser (für die Bedienung) | Alle Seiten entstehen auf dem Server; Formulare genügen. Das hält den Code klein und erlaubt eine strenge Content-Security-Policy. Seit CR-03 gibt es genau eine kleine Skriptdatei, und nur für die Systembenachrichtigung, die ohne JavaScript nicht möglich ist ([ADR-007](../architecture/adr/ADR-007-javascript-fuer-systembenachrichtigungen.md)). |
| DI-Framework | drei Objekte lassen sich von Hand verdrahten ([ADR-004](../architecture/adr/ADR-004-schnittstellen-und-dependency-injection.md)) |
| Observer / Ereignisse | Jeder Befehl ist ein kurzer Prozess; auch die Webseite wird nur nach einer Aktion des Nutzers neu geladen. Es gibt keine Anzeige, die sich von selbst aktualisieren müsste. |
| Getter/Setter für `Task` | Ein unveränderlicher `dataclass` ist kürzer und sicherer: Änderungen laufen nur über den Service, der dabei validiert. |
| Klassenhierarchie für Sortierstrategien | zwei Kriterien → zwei Schlüsselfunktionen in einer Tabelle (4.3) |

**Komposition vor Vererbung:** Im fachlichen Modell gibt es keine Vererbung. Die einzige Vererbung betrifft die Ausnahmen (`TodoError` → `ValidationError`, …). Das ist eine echte und stabile ist-ein-Beziehung. Die Schnittstellen sind `Protocol`s: Implementierungen müssen nicht erben, sie müssen nur die Operationen anbieten.

## 4 Entwurfsmuster

### 4.1 Repository (Hauptmuster)

Beschreibung nach dem Schema von Gamma u. a. (Foliensatz „Softwaredesign“). Das Muster selbst stammt nicht aus dem GoF-Katalog, sondern aus Fowler, *Patterns of Enterprise Application Architecture* (2002).

| Teil | Inhalt |
|---|---|
| **Pattern Name** | Repository |
| **Intent** | Den Zugriff auf gespeicherte Objekte hinter einer sammlungsartigen Schnittstelle kapseln, sodass die Geschäftslogik nicht weiß, wie und wo gespeichert wird. |
| **Motivation** | Ohne Repository würde der `TaskService` selbst JSON lesen und schreiben. Jeder Test bräuchte dann eine echte Datei, und ein Wechsel auf SQLite würde die Geschäftslogik ändern (verletzt QS-1 und QS-3). |
| **Applicability** | wenn Geschäftslogik ohne Datenspeicher getestet werden soll; wenn die Speichertechnik austauschbar sein soll; wenn Umwandlung zwischen Objekten und Speicherformat an einer Stelle gebündelt werden soll |
| **Structure** | siehe Diagramm unten |
| **Participants** | **Client** `TaskService`: nutzt die Schnittstelle. **Repository** `ITaskRepository`: `load()`, `save()`. **Concrete Repositories** `JsonTaskRepository` (Datei), `InMemoryTaskRepository` (Test). **Domain Objects** `TaskCollection`, `Task`. |
| **Collaboration** | Der Service lädt die Sammlung, ändert sie über ihre Operationen und gibt sie zum Speichern zurück ([sd Anlegen](02-sequenzdiagramme.md#21-sd-aufgabe-anlegen-uc-01)). |
| **Consequences** | **+** Logik ohne Datei testbar; Speicher austauschbar; Dateiformat an einer Stelle. **−** zusätzliche Schnittstelle und Klassen; bei jeder Änderung wird hier die ganze Sammlung geladen und gespeichert (für ≤ 1.000 Aufgaben unkritisch, NFR-01); die Test-Attrappe kann vom echten Verhalten abweichen, daher zusätzliche Integrationstests. |
| **Related Patterns** | Dependency Injection (wie das Repository zum Service kommt), Strategy (austauschbare Implementierung hinter einer Schnittstelle) |

```mermaid
classDiagram
    direction LR
    class TaskService
    class ITaskRepository {
        <<interface>>
        +load() TaskCollection
        +save(collection: TaskCollection) None
    }
    class JsonTaskRepository
    class InMemoryTaskRepository {
        <<test double>>
    }
    TaskService --> "1" ITaskRepository
    JsonTaskRepository ..|> ITaskRepository
    InMemoryTaskRepository ..|> ITaskRepository
```

### 4.2 Dependency Injection (Konstruktorinjektion)

| Teil | Inhalt |
|---|---|
| **Intent** | Ein Objekt erzeugt seine Abhängigkeiten nicht selbst, sondern bekommt sie von außen übergeben. |
| **Umsetzung** | `TaskService(repository, clock)`; `CommandLineInterface(service, input_func, out, err)`; `WebInterface(service)`. Erzeugt wird alles in `main()` (Composition Root; `__main__.py` bzw. `web_main.py`). |
| **Consequences** | **+** Im Test werden `FixedClock` und `InMemoryTaskRepository` übergeben, die CLI bekommt vorbereitete Eingaben und eine Textpuffer-Ausgabe. **−** Man muss in `main()` nachsehen, welche Implementierung zur Laufzeit verwendet wird. |

### 4.3 Strategy in funktionaler Form (Sortierung)

| Teil | Inhalt |
|---|---|
| **Intent** | Austauschbare Sortierregeln kapseln, sodass `list_tasks` die Regel nur auswählt und anwendet. |
| **Umsetzung** | Statt einer abstrakten Klasse `SortStrategy` mit Unterklassen gibt es eine Tabelle `SortKey → Schlüsselfunktion` (siehe [Klassendiagramm 1.3](01-klassendiagramm.md#taskservice-und-schnittstellen-servicepy-geschäftslogikschicht)). In Python sind Funktionen Objekte; eine Schlüsselfunktion übernimmt die Rolle der Concrete Strategy. |
| **Consequences** | **+** keine `if/elif`-Kette je Kriterium; jede Regel einzeln testbar; sehr wenig Code. **−** Ein neues Kriterium braucht einen Eintrag in `SortKey` und in der Tabelle (siehe OCP). |

### 4.4 Test Double (Fake)

`InMemoryTaskRepository` und `FixedClock` sind **Fakes**: einfache, aber funktionierende Implementierungen der Schnittstellen nur für Tests. Erst durch DIP und Dependency Injection sind sie einsetzbar.

### 4.5 Verhältnis zu MVC

MVC wurde in der Architektur als eigener Stil verworfen ([02-architekturstil.md](../architecture/02-architekturstil.md#21-betrachtete-alternativen)). Die Grundidee ist trotzdem erkennbar: `TaskService` und Domain entsprechen dem **Model** (Daten und Geschäftslogik), `CommandLineInterface` übernimmt **Controller** (Eingabe verarbeiten) und **View** (Ausgabe) zusammen. Bei einer Kommandozeile gibt es keine dauerhafte Anzeige, die das Model über Änderungen benachrichtigen müsste. Eine Trennung von View und Controller brächte daher keinen Nutzen. In der Weboberfläche (CR-02) sind die Rollen dagegen auf zwei Module verteilt: `WebInterface` ist der **Controller** (Anfrage auswerten, Service aufrufen), `web_views` die **View** (HTML erzeugen). Das ist die serverseitige Form von MVC: Die Seite wird nach jeder Aktion neu erzeugt statt über Ereignisse aktualisiert. Wie in MVC kennt das Model die Präsentation nicht.

## 5 Selbstbewertung des Entwurfs

Bewertung nach dem Vorgehen der Vorlesung (Prinzip → Befund → Verbesserung):

| Prinzip | Befund | Entscheidung / Verbesserung |
|---|---|---|
| SRP / Kohäsion | `CommandLineInterface` liest Befehle, führt den Löschdialog und formatiert die Tabelle. | Akzeptiert, weil alles Präsentation ist. Überschreitet `cli.py` etwa 250 Zeilen, wird `TableFormatter` ausgelagert. |
| Kopplung | Jede Service-Operation lädt und speichert die **ganze** Sammlung. Der Service ist damit an ein „alles laden“-Modell gebunden. | Für ≤ 1.000 Aufgaben unkritisch (NFR-01, Nachweis per Lasttest). Bei großen Datenmengen bräuchte `ITaskRepository` feinere Operationen (z. B. `add`, `update`). Das wäre eine Änderung der Schnittstelle. |
| Information Hiding | `Task`-Attribute sind öffentlich lesbar. | Akzeptiert: `frozen` verhindert Änderungen, Lesen ist für die Anzeige nötig. |
| DRY | Datum wird an zwei Stellen umgewandelt (TT.MM.JJJJ in der CLI, ISO in der Datei). | Akzeptiert: zwei verschiedene Formate für zwei Zwecke (Nutzer vs. Datei), keine doppelte Regel. |
| DRY (im Review gefunden) | Im ersten Entwurf prüfte der Service Titel und Beschreibung. Beim Laden der Datei hätten dieselben Regeln ein zweites Mal im Repository stehen müssen. | **Verbessert:** Die Regeln sind Invarianten von `Task` und werden im Konstruktor geprüft. Service und Repository erzeugen Aufgaben nur über diesen Konstruktor. |
| DRY (bei CR-02 hingenommen, im Review #74 behoben) | Ein Datum im Format TT.MM.JJJJ wurde an zwei Stellen gelesen (`CommandLineInterface._parse_date`, `web.parse_due`) und an fünf Stellen mit `"%d.%m.%Y"` ausgegeben. Bei CR-02 wurde das bewusst hingenommen, um den bestehenden Code nicht zu ändern. | **Verbessert:** `parse_date` und `format_date` stehen in `model.py` (Glossar „Frist“) und werden von CLI und Web genutzt. `web.parse_due` behandelt nur noch, was es zusätzlich gibt: leeres Feld und JJJJ-MM-TT. Im Modell statt in einem Präsentationsmodul, weil das Format zum Glossarbegriff „Frist“ gehört und beide Oberflächen das Modell ohnehin kennen. Bis CR-05 brauchte es auch der Service für den Text der Erinnerungs-E-Mail. |
| SRP (Web) | `web.py` enthält Use-Case-Ablauf (`WebInterface`) **und** die Anbindung an HTTP (`make_server`, `Handler`). | Akzeptiert: Beides ist Präsentation, der `Handler` ist kurz und nur ein Übersetzer. Würde der Schutz vor fremden Seiten umfangreicher, käme er in ein eigenes Modul. |
| Separation of Concerns | Format- und Regelprüfung sind auf CLI und Domain verteilt. | Bewusst ([Schichtregel 5](../architecture/02-architekturstil.md#23-schichtregeln)): Die CLI prüft nur, ob ein Text *lesbar* ist; *fachlich zulässig* entscheidet die Domain (`Task`, `TaskCollection`). |
