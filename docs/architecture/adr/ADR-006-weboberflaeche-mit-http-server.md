# ADR-006: Weboberfläche mit `http.server` aus der Standardbibliothek

| Feld | Inhalt |
|---|---|
| **Status** | Akzeptiert (08.12.2026), durch [CR-02](../../change-request.md#cr-02-bedienung-im-browser). Der Punkt „kein JavaScript“ wurde am 10.12.2026 durch [ADR-007](ADR-007-javascript-fuer-systembenachrichtigungen.md) geändert: eine eigene Skriptdatei nur für Systembenachrichtigungen (CR-03). |
| **Entscheidungsebene** | Technologie-Stack, Verteilung und Herkunft von Komponenten |
| **Betrifft** | RB-05, RB-06, REQ-22, NFR-03, NFR-05, NFR-08 |

## Kontext

Durch CR-02 muss der To-do-Manager im Browser bedient werden können (RB-05, REQ-22). Die Kommandozeile bleibt erhalten. Die Daten sollen weiterhin nur auf dem eigenen Rechner liegen (NFR-05), und das Programm soll ohne kostenpflichtige oder schwer zu installierende Bestandteile laufen (RB-06, ADR-003).

Dank der Schichtenarchitektur ([ADR-001](ADR-001-schichtenarchitektur.md)) betrifft die Änderung nur die Präsentationsschicht: Eine neue Komponente **Web** nutzt denselben `TaskService` wie die CLI.

## Entscheidung

Die Weboberfläche läuft als kleiner **lokaler Webserver aus der Python-Standardbibliothek** (`http.server.HTTPServer`). Die Seiten werden **auf dem Server als HTML erzeugt** (Formulare und Links, kein JavaScript). Das Design kommt aus einer eigenen CSS-Datei.

- Gestartet wird mit `todo-web`. Der Server lauscht **nur auf `127.0.0.1`** und öffnet den Browser.
- `WebInterface` (Datei `web.py`) ordnet jede Anfrage einer Seite zu und kennt kein Netzwerk; `make_server` verbindet es mit `http.server`. So ist die Oberfläche ohne Server testbar (wie die CLI ohne Terminal).
- Der Server bearbeitet **eine Anfrage nach der anderen**. Zwei gleichzeitige Änderungen können sich beim Laden und Speichern der Datei deshalb nicht gegenseitig überschreiben. *(präzisiert am 09.12.2026, siehe Nachtrag)*
- Nach jedem Formular folgt eine Weiterleitung (**Post/Redirect/Get**), damit „Neu laden“ nichts doppelt anlegt.

**Betrachtete Alternativen**

| Alternative | Vorteile | Warum verworfen |
|---|---|---|
| **Flask** (Drittanbieter) | verbreitet, kompakter Code, Vorlagen mit Jinja2 | zusätzliche Abhängigkeiten zur Laufzeit; widerspricht der Linie von ADR-003/ADR-005; mehr „Magie“, die man erklären können muss |
| **FastAPI** + JavaScript-Frontend (z. B. React) | modernes Programmiermodell, interaktive Oberfläche | zwei Technologien und ein Build-Schritt; im Zeitrahmen (RB-02) mit voller Dokumentation und Tests zu aufwendig |
| **Desktop-Fenster** (`tkinter`) | in der Standardbibliothek | kein Browser, wie es RB-05 nach CR-02 verlangt; altmodisches Aussehen |
| **Ersetzen der CLI** statt Ergänzen | weniger Code | fertiger, getesteter Code und Akzeptanztests würden verworfen; die Ergänzung zeigt den Nutzen der Schichtenarchitektur |

## Konsequenzen

**Positiv**

- + Keine neue Laufzeitabhängigkeit; Installation bleibt `pip install -e .` (RB-06, NFR-08).
- + `TaskService`, Domain und Datenzugriff bleiben **unverändert**. CLI und Web teilen sich Regeln und Datei (REQ-22).
- + Ohne JavaScript bleibt die Oberfläche einfach, barrierearm und mit normalen Unit-Tests prüfbar.
- + Sicherheit trotz lokalem Server: nur `127.0.0.1`; Anfragen mit fremdem `Host` (DNS-Rebinding) oder fremdem `Origin` (Cross-Site Request Forgery) werden abgelehnt; alle Nutzereingaben werden beim Ausgeben maskiert; `Content-Security-Policy` erlaubt nur eigene Dateien (NFR-05).

**Negativ**

- − `http.server` ist laut Python-Dokumentation nicht für den Betrieb im Internet gedacht. Das ist hier gewollt, weil der Server nur lokal für eine Person läuft (A-01).
- − Seiten werden bei jeder Aktion neu geladen; ohne JavaScript gibt es keine Animationen oder Drag-and-drop.
- − Mehr Code für HTML-Erzeugung als mit einer Vorlagen-Bibliothek.

## Nachtrag (09.12.2026, #45 und #49)

Zwei Fehler aus dem manuellen Browsertest haben die Umsetzung präzisiert, die Entscheidung selbst bleibt:

- **Verbindungen in eigenen Threads, Bearbeitung nacheinander (#49).** Chrome öffnet Verbindungen vorsorglich, ohne etwas zu schicken. Ein Server, der nur eine Verbindung nach der anderen annimmt, wartete auf so eine leere Verbindung und beantwortete nichts mehr. Jetzt bekommt jede Verbindung einen Thread (`ThreadingHTTPServer`), leere Verbindungen werden nach 30 Sekunden geschlossen. Die eigentliche Bearbeitung (`WebInterface.handle`, also Laden, Ändern, Speichern) ist durch eine Sperre geschützt und läuft weiterhin **nacheinander**. Die Begründung oben gilt damit unverändert.
- **Port exklusiv (#45).** Unter Windows erlaubte `SO_REUSEADDR` mehrere Server auf demselben Port. Der Port wird dort jetzt mit `SO_EXCLUSIVEADDRUSE` geöffnet.
