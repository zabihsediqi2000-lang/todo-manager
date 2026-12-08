# ADR-001: Schichtenarchitektur mit drei Schichten

| Feld | Inhalt |
|---|---|
| **Status** | Akzeptiert (07.12.2026); Nachtrag zu CR-02 (08.12.2026) |
| **Entscheidungsebene** | Architekturstil |
| **Betrifft** | NFR-04, NFR-06, QS-1, QS-3 |

## Kontext

Der To-do-Manager ist ein Kommandozeilenprogramm für **einen** Nutzer (A-01), entwickelt von **einer** Person in etwa zwei Wochen (RB-02, RB-03). Die wichtigsten Qualitätsanforderungen sind:

- **Testbarkeit** (NFR-06, QS-1): Die Kernlogik muss ohne Terminal, ohne echte Datei und ohne echtes Datum getestet werden können, mit mindestens 80 % Abdeckung.
- **Änderbarkeit** (QS-3): Das Speicherformat soll austauschbar sein, ohne die Logik zu ändern.
- **Schutz vor Fehlbedienung** (NFR-04): Eingaben sollen einheitlich und an einer Stelle geprüft werden.

Die Projektaufgabe verlangt ausdrücklich, keinen Monolithen in einer einzigen Datei zu bauen.

## Entscheidung

Wir verwenden eine **Schichtenarchitektur mit drei Schichten**: **Präsentation** (CLI), **Geschäftslogik** (TaskService, Domain) und **Datenzugriff** (JsonTaskRepository, SystemClock). Ausgeliefert wird sie als **ein einziger Prozess** („modularer Monolith“). Es gelten die Schichtregeln aus [02-architekturstil.md](../02-architekturstil.md#23-schichtregeln): Aufrufe nur nach unten, nur über Schnittstellen, Validierung nur in der Geschäftslogik.

**Begründung:** Die Schichten trennen genau die drei Zuständigkeiten, die sich unabhängig voneinander ändern und testen lassen sollen: Ein-/Ausgabe, Regeln und Speicherung. Das folgt direkt aus den ADD-Taktiken „Zuständigkeiten trennen“ und „Datenzugriff kapseln“ ([01](../01-architekturtreiber-und-add.md)).

**Betrachtete Alternativen** (ausführlich in [02-architekturstil.md](../02-architekturstil.md#21-betrachtete-alternativen)):

| Alternative | Warum verworfen |
|---|---|
| Unstrukturierter Monolith (ein Skript) | Logik nicht isoliert testbar; widerspricht der Projektaufgabe |
| Model-View-Controller | Bei einer Kommandozeile fallen View und Controller zusammen; kein Vorteil gegenüber Schichten |
| Microservices | Netzwerk nötig (verletzt NFR-05); für eine Person und zwei Wochen viel zu aufwendig (YAGNI) |
| Ereignisgesteuert / Serverless | Keine asynchronen Ereignisse im Problem; Cloud verletzt NFR-05 und RB-06 |

## Konsequenzen

**Positiv**

- + Die Geschäftslogik ist ohne Terminal und ohne Datei testbar (QS-1).
- + Eine spätere grafische Oberfläche könnte die Präsentationsschicht ersetzen, ohne die Logik zu ändern.
- + Klare Zuständigkeiten machen den Code verständlich: Für jede Änderung ist klar, welche Datei betroffen ist.
- + Einfach zu betreiben: ein Prozess, keine Infrastruktur.

**Negativ**

- − Mehr Dateien und mehr Code als bei einem einzelnen Skript; für ein so kleines Programm wirkt das zunächst aufwendig.
- − Einfache Änderungen (z. B. ein neues Feld) können **alle drei Schichten** betreffen: Eingabe, Regel, Speicherung.
- − Jeder Aufruf läuft durch alle Schichten (Overhead durch Schichtwechsel). Bei 1.000 Aufgaben ist das vernachlässigbar (NFR-01).
- − Die Schichtregeln werden nicht automatisch erzwungen. Sie müssen im Code-Review eingehalten werden.

## Nachtrag zu CR-02 (08.12.2026)

Der Kontext oben beschreibt den Stand vom 07.12.2026 („Kommandozeilenprogramm“) und bleibt als Entscheidungsgrundlage unverändert stehen. Mit [CR-02](../../change-request.md#cr-02-bedienung-im-browser) kam die Bedienung im Browser hinzu. Die Präsentationsschicht hat jetzt **zwei Komponenten**, CLI und Web ([ADR-006](ADR-006-weboberflaeche-mit-http-server.md)). Die oben vorhergesagte positive Konsequenz „eine spätere grafische Oberfläche … ohne die Logik zu ändern“ ist eingetreten: Geschäftslogik und Datenzugriff blieben unverändert (siehe [02-architekturstil.md, 2.5](../02-architekturstil.md#25-bewährung-bei-der-änderung-cr-02)). Die Entscheidung bleibt deshalb gültig.
