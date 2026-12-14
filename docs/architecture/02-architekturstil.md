# 2 Architekturstil

## 2.1 Betrachtete Alternativen

Die Stile aus Kursbuch Kap. 3.3 wurden gegen die Architekturtreiber ([01](01-architekturtreiber-und-add.md)) und die Randbedingungen bewertet.

| Stil | Testbarkeit (NFR-06) | Änderbarkeit (QS-3) | Vertraulichkeit (NFR-05) | Komplexität / Aufwand (RB-02, RB-03) | Bewertung |
|---|---|---|---|---|---|
| **Unstrukturierter Monolith** (ein Skript, alles in einer Datei) | schlecht – Logik ist mit Ein-/Ausgabe und Dateizugriff vermischt | schlecht – enge Kopplung, jede Änderung betrifft alles | gut | sehr gering | ✗ Widerspricht der Projektaufgabe („kein Monolith in einer Datei“) und QS-1 |
| **Schichtenarchitektur** (Präsentation, Logik, Datenzugriff) | gut – Logik ohne Oberfläche und Datei testbar | gut – Speicher nur in der Datenzugriffsschicht | gut | gering | ✓ **gewählt** |
| **Model-View-Controller** | gut | gut | gut | gering | ○ möglich, aber für eine Kommandozeile fallen View und Controller zusammen (ein Befehl = eine Ausgabe); bringt gegenüber Schichten keinen Vorteil. Auch die Weboberfläche (CR-02) braucht kein MVC: jede Seite ist die Antwort auf genau eine Anfrage, die Präsentationsschicht deckt das ab |
| **Microservices** | mittel – viele Dienste, Integrationstests aufwendig | gut | schlecht – Dienste kommunizieren über das Netzwerk | sehr hoch | ✗ für ein Einzelnutzer-Programm überdimensioniert (YAGNI), verletzt NFR-05 |
| **Ereignisgesteuert / Serverless** | mittel – Abläufe schwer nachvollziehbar | gut | schlecht – Cloud-Dienste nötig | hoch | ✗ keine asynchronen Ereignisse im Problem; Cloud verletzt NFR-05 und RB-06 |

## 2.2 Entscheidung

Das System wird als **Schichtenarchitektur mit drei Schichten** umgesetzt und als **ein einziger Prozess** ausgeliefert (ein „modularer Monolith“: ein Programm, intern sauber in Schichten getrennt). Details und Konsequenzen: [ADR-001](adr/ADR-001-schichtenarchitektur.md).

```mermaid
flowchart TB
    P["<b>Präsentationsschicht</b><br/>CLI · Web (CR-02)"]
    L["<b>Geschäftslogikschicht</b><br/>TaskService · Domain<br/>(definiert ITaskRepository, IClock)"]
    D["<b>Datenzugriffsschicht</b><br/>JsonTaskRepository · SystemClock"]
    P -- "ruft auf über ITaskService" --> L
    L -- "ruft auf über ITaskRepository, IClock" --> D
```

## 2.3 Schichtregeln

1. **Strikte Schichtung:** Eine Schicht ruft nur die direkt darunterliegende Schicht auf. CLI und Web greifen **nie** direkt auf die Datei zu.
2. **Kommunikation nur über Schnittstellen:** CLI und Web → `ITaskService`; TaskService → `ITaskRepository` und `IClock`.
3. **Abhängigkeitsumkehr:** Die Schnittstellen `ITaskRepository` und `IClock` gehören zur **Geschäftslogikschicht**. Sie legt fest, *was* sie braucht; die Datenzugriffsschicht setzt es um. Dadurch hängt die Geschäftslogik von keiner konkreten Speichertechnik ab ([ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md)).
4. **Gemeinsames Vokabular:** Die Datentypen der Domäne (`Task`, `Priority`, `Status`) dürfen alle Schichten verwenden. Sie enthalten keine Ein-/Ausgabe und keinen Dateizugriff.
5. **Validierung an genau einer Stelle:** Fachliche Regeln (z. B. Titel 1–100 Zeichen) prüft nur die Geschäftslogik. CLI und Web wandeln nur Text in Datentypen um (z. B. „18.12.2026“ in ein Datum) und melden Formatfehler.

## 2.4 Trade-off

Wir tauschen **etwas mehr Struktur und Indirektion** (mehrere Module, Schnittstellen, Übergabe von Abhängigkeiten) gegen **hohe Testbarkeit und Änderbarkeit**.

- **Gewonnen:** Die Kernlogik ist ohne Terminal und ohne Datei testbar (QS-1); das Speicherformat ist austauschbar (QS-3).
- **Aufgegeben:** Für ein so kleines Programm ist der Code länger als bei einem einzelnen Skript. Jeder Aufruf durchläuft alle Schichten, was einen (hier vernachlässigbaren) Mehraufwand zur Laufzeit bedeutet (Kursbuch: „Overhead durch Schichtwechsel“).
- **Bewusst nicht verfolgt:** Unabhängige Skalierung oder Verteilung einzelner Teile. Sie ist für ein Einzelnutzer-Programm nicht nötig (A-01).

## 2.5 Bewährung bei der Änderung CR-02

Mit [CR-02](../change-request.md#cr-02-bedienung-im-browser) kam die Bedienung im Browser hinzu. Die Weboberfläche wurde als **zweite Komponente der Präsentationsschicht** ergänzt (`web.py`, `web_views.py`, `web_main.py`, `static/style.css`), die dieselbe Schnittstelle `ITaskService` nutzt wie die CLI ([ADR-006](adr/ADR-006-weboberflaeche-mit-http-server.md)).

Ergebnis: Der Merge der Weboberfläche (PR #27) hat **keine einzige bestehende Quelldatei geändert**, nur vier neue hinzugefügt (prüfbar mit `git diff --stat 18d7e19 4fc291a -- src`). Alle Regeln (Titel, Frist, Status, Löschbestätigung im Ablauf) gelten in beiden Oberflächen gleich, weil sie nur in der Geschäftslogik stehen. Damit hat sich die Entscheidung für Schichten bei einer echten Änderung bewährt: genau der Fall, den ADR-001 als positive Konsequenz vorhergesagt hat.

## 2.6 Bewährung bei den Änderungen CR-04 und CR-05

Mit [CR-04](../change-request.md#cr-04-erinnerung-per-e-mail) kam am 10.12.2026 die Erinnerung per E-Mail hinzu, also zum ersten Mal eine Verbindung nach außen. Sie wurde wie Datei und Uhr behandelt: Die Geschäftslogik definierte die Schnittstelle `IMailer`, die neue Komponente `SmtpMailer` (`mail.py`) in der Datenzugriffs-/Infrastrukturschicht setzte sie um ([ADR-008](adr/ADR-008-e-mail-mit-smtplib.md)). In `service.py` und `model.py` wurde **keine bestehende Zeile geändert**, nur ergänzt (`IMailer`, `send_reminder`, `MailError`). Geändert wurden nur die CLI (neuer Befehl `erinnern`) und die Composition Root `__main__.py` (prüfbar mit `git diff --stat b807e9a 5c561fb -- src`).

Mit [CR-05](../change-request.md#cr-05-erinnerung-per-e-mail-entfernen) wurde die Erinnerung per E-Mail am 14.12.2026 wieder entfernt. Auch das blieb auf die Ränder beschränkt: Gelöscht wurden `mail.py` und genau die Teile, die CR-04 ergänzt hatte. Weboberfläche, Repository und Uhr blieben **unverändert**, und keine andere Regel musste angepasst werden (prüfbar mit `git diff --stat e186458 2541609 -- src`: 349 Zeilen gelöscht, davon 203 in `mail.py`; die 18 ergänzten Zeilen sind Kommentare und ein gekürzter Import). Damit hat sich die Schichtenarchitektur auch beim Zurücknehmen einer Funktion bewährt.
