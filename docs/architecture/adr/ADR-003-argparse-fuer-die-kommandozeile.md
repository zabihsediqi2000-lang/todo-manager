# ADR-003: `argparse` aus der Standardbibliothek für die Kommandozeile

| Feld | Inhalt |
|---|---|
| **Status** | Akzeptiert (07.12.2026) |
| **Entscheidungsebene** | Technologie-Stack und Herkunft von Komponenten (eigene/Standard vs. Drittanbieter) |
| **Betrifft** | RB-05, NFR-03, NFR-04, NFR-08 |

## Kontext

Die Bedienung erfolgt über die Kommandozeile (RB-05). Gebraucht werden Unterbefehle für die Use Cases UC-01 bis UC-05 und UC-09 (festgelegt im [Detailentwurf](../../design/01-klassendiagramm.md#befehle-der-kommandozeile): `neu`, `bearbeiten`, `loeschen`, `status`, `liste`, `zeigen`), Optionen (z. B. `--prioritaet`, `--frist`, `--sortieren`) und eine automatisch erzeugte Hilfe (`--help`). Die Hilfe ist für NFR-03 wichtig: Testpersonen sollen eine Aufgabe in höchstens 2 Minuten nur mit `--help` anlegen können.

Python bietet dafür das Modul `argparse` in der Standardbibliothek. Daneben gibt es verbreitete Drittanbieter-Bibliotheken.

## Entscheidung

Wir verwenden **`argparse`** aus der Standardbibliothek mit **Unterbefehlen** (`add_subparsers`).

**Begründung:** `argparse` deckt alles Nötige ab: Unterbefehle, Optionen, Auswahllisten (`choices`) und eine automatische Hilfe. Es ist in Python 3.12 enthalten. Damit hat das Programm **keine Laufzeitabhängigkeiten von Drittanbietern** (Herkunft der Komponenten: Standardbibliothek). Das macht Installation und Betrieb auf beiden Betriebssystemen einfach (NFR-08).

**Betrachtete Alternativen**

| Alternative | Vorteile | Warum verworfen |
|---|---|---|
| **Click** (Drittanbieter) | kompakter Code mit Dekoratoren, gute Testhilfen | zusätzliche Abhängigkeit, die installiert und gepflegt werden muss; für sechs Befehle kein entscheidender Vorteil |
| **Typer** (Drittanbieter, baut auf Click auf) | Befehle aus Typannotationen, schöne Hilfe | zwei zusätzliche Abhängigkeiten; mehr „Magie“, die man in der Prüfung erklären können muss |
| **Eigener Parser / interaktives Menü** | volle Kontrolle | mehr Code und mehr Fehlerquellen; keine Standard-Hilfe; ein Menü passt schlecht zu Skripten und automatischen Tests |

## Konsequenzen

**Positiv**

- + Keine Drittanbieter-Abhängigkeit zur Laufzeit; nichts zu installieren außer Python.
- + Die Hilfe (`--help`) wird automatisch aus den Definitionen erzeugt und bleibt damit aktuell (NFR-03).
- + Ungültige Auswahlwerte (z. B. eine unbekannte Sortierung) lehnt `argparse` mit Nennung der erlaubten Werte ab (NFR-04).
- + Die CLI ist testbar, indem man eine Liste von Argumenten übergibt, ohne ein echtes Terminal.

**Negativ**

- − Mehr Schreibarbeit (Boilerplate) als mit Click oder Typer.
- − Die Standardmeldungen von `argparse` sind **englisch** („usage:“, „invalid choice“). Für deutsche Meldungen müssen eigene Texte und Prüfungen ergänzt werden; ganz einheitlich deutsch wird die Hilfe nicht ohne Zusatzaufwand.
- − `argparse` beendet das Programm bei Fehlern selbst (`SystemExit`). Das muss in Tests berücksichtigt werden.
