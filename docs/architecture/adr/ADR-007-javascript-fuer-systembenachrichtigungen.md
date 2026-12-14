# ADR-007: Systembenachrichtigungen über den Browser, mit einer eigenen JavaScript-Datei

| Feld | Inhalt |
|---|---|
| **Status** | Akzeptiert (10.12.2026), durch [CR-03](../../change-request.md#cr-03-dringende-aufgaben-hervorheben-und-erinnern); ändert [ADR-006](ADR-006-weboberflaeche-mit-http-server.md) im Punkt „kein JavaScript“ |
| **Entscheidungsebene** | Technologie-Stack und Herkunft von Komponenten |
| **Betrifft** | REQ-25, REQ-26, NFR-05, NFR-08 |

## Kontext

Durch CR-03 soll der To-do-Manager an fällige Aufgaben erinnern, und zwar auch mit einer **Systembenachrichtigung** (Pop-up des Betriebssystems, REQ-26), die man bemerkt, wenn ein anderes Fenster im Vordergrund ist.

Bisher gilt [ADR-006](ADR-006-weboberflaeche-mit-http-server.md): Die Seiten werden auf dem Server erzeugt, **ohne JavaScript**; die `Content-Security-Policy` erlaubt nur eigene CSS-Dateien. Eine Webseite kann eine Systembenachrichtigung aber nur über die Notification-Schnittstelle des Browsers auslösen, und die ist nur mit JavaScript erreichbar. Python selbst bringt keine plattformunabhängige Benachrichtigung mit.

## Entscheidung

Die Weboberfläche bekommt **eine eigene, kleine JavaScript-Datei** (`static/erinnerung.js`), die **nur** für die Benachrichtigung zuständig ist:

- Ein Knopf „Erinnerungen am Computer aktivieren“ fragt den Browser um Erlaubnis. Ohne JavaScript bleibt er unsichtbar.
- Ist die Erlaubnis erteilt, fragt das Skript beim Laden und danach alle 15 Minuten die Adresse `/erinnerungen` ab. Der Server antwortet mit den fälligen Aufgaben als JSON. Für jede Aufgabe, an die an diesem Tag noch nicht erinnert wurde, zeigt das Skript eine Benachrichtigung; welche schon gemeldet wurden, merkt es sich im Speicher des Browsers (`localStorage`).
- Welche Aufgaben fällig sind, entscheidet **weiter der Server** (`TaskService`, Glossar „Fällig“). Das Skript enthält keine Geschäftsregel.
- Alle Seiten funktionieren weiterhin **ohne JavaScript**; der Erinnerungshinweis über der Liste (REQ-25) wird auf dem Server erzeugt („Progressive Enhancement“).
- Die `Content-Security-Policy` wird nur so weit geöffnet wie nötig: `script-src 'self'` (nur diese eigene Datei, kein eingebetteter Code) und `connect-src 'self'` (Abfragen nur an den eigenen Server).

**Betrachtete Alternativen**

| Alternative | Vorteile | Warum verworfen |
|---|---|---|
| **Windows-Benachrichtigung aus Python** (PowerShell-Aufruf, geplant über die Windows-Aufgabenplanung) | erinnert auch, wenn der Browser geschlossen ist | nur unter Windows, verletzt NFR-08 (Linux); ein Eingriff in die Systemeinstellungen des Nutzers; automatisch kaum testbar |
| **Zusatzpaket** (z. B. `plyer`) | eine Funktion für mehrere Systeme | erste Laufzeitabhängigkeit von PyPI (bisher keine, ADR-003/ADR-005); unter Linux zusätzlich Systempakete nötig |
| **Seite regelmäßig neu laden** (`<meta http-equiv="refresh">`) statt Abfrage | kein Abfrage-Endpunkt nötig | löscht halb ausgefüllte Formulare; zeigt trotzdem kein Pop-up |
| **Erinnerung per E-Mail** (`smtplib` aus der Standardbibliothek, Befehl z. B. `todo erinnern --mail`, gestartet über die Aufgabenplanung) | erinnert auch bei geschlossenem Browser und auf dem Handy; keine Zusatzpakete | Aufgabentitel verlassen den Rechner und liegen beim Mail-Anbieter, das verletzt NFR-05; das Programm bräuchte Zugangsdaten zu einem Mail-Konto (z. B. App-Passwort), die sicher außerhalb des Repositorys gespeichert werden müssten; braucht zusätzlich die Aufgabenplanung wie die erste Alternative. Erwogen am 10.12.2026 und zunächst als Won't eingestuft; am selben Tag als **Ergänzung** (nicht als Ersatz für das Pop-up) durch CR-04 umgesetzt, siehe [ADR-008](ADR-008-e-mail-mit-smtplib.md); am 14.12.2026 durch CR-05 wieder entfernt. |
| **Keine Systembenachrichtigung** | ADR-006 bleibt unverändert | erfüllt den Wunsch des Nutzers nicht; REQ-25 allein erinnert nur, wenn man die Seite ansieht |

## Konsequenzen

**Positiv**

- + Funktioniert unter Windows und Linux gleich, weil der Browser die Benachrichtigung an das Betriebssystem weitergibt (NFR-08).
- + Keine neue Abhängigkeit; die Laufzeit bleibt bei der Standardbibliothek.
- + Die Regel „fällig“ bleibt an einer Stelle im Server (DRY) und wird mit normalen Unit-Tests geprüft.
- + Wer JavaScript oder Benachrichtigungen ablehnt, verliert nichts außer dem Pop-up.

**Negativ**

- − Erinnert nur, solange `todo-web` läuft **und** die Seite in einem Tab geöffnet ist. Dafür ist die Lösung ohne Eingriff in das System des Nutzers möglich. Eine Erinnerung bei geschlossenem Browser bleibt eine mögliche Erweiterung (erste Alternative).
- − Die Sicherheitsrichtlinie ist etwas weiter als vorher. Das Risiko bleibt klein: nur Dateien vom eigenen Server, kein eingebetteter Code, alle Nutzereingaben werden weiterhin maskiert, und das Skript setzt Titel nur als Text in die Benachrichtigung ein.
- − Das JavaScript selbst wird nicht mit pytest getestet. Geprüft wird es mit einem manuellen Browsertest (M-07); der Server-Teil (`/erinnerungen`) hat Unit-Tests.
