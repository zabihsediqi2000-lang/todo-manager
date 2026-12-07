# 2 Architekturstil

## 2.1 Betrachtete Alternativen

Die Stile aus Kursbuch Kap. 3.3 wurden gegen die Architekturtreiber ([01](01-architekturtreiber-und-add.md)) und die Randbedingungen bewertet.

| Stil | Testbarkeit (NFR-06) | Änderbarkeit (QS-3) | Vertraulichkeit (NFR-05) | Komplexität / Aufwand (RB-02, RB-03) | Bewertung |
|---|---|---|---|---|---|
| **Unstrukturierter Monolith** (ein Skript, alles in einer Datei) | schlecht – Logik ist mit Ein-/Ausgabe und Dateizugriff vermischt | schlecht – enge Kopplung, jede Änderung betrifft alles | gut | sehr gering | ✗ Widerspricht der Projektaufgabe („kein Monolith in einer Datei“) und QS-1 |
| **Schichtenarchitektur** (Präsentation, Logik, Datenzugriff) | gut – Logik ohne Oberfläche und Datei testbar | gut – Speicher nur in der Datenzugriffsschicht | gut | gering | ✓ **gewählt** |
| **Model-View-Controller** | gut | gut | gut | gering | ○ möglich, aber für eine Kommandozeile fallen View und Controller zusammen (ein Befehl = eine Ausgabe); bringt gegenüber Schichten keinen Vorteil |
| **Microservices** | mittel – viele Dienste, Integrationstests aufwendig | gut | schlecht – Dienste kommunizieren über das Netzwerk | sehr hoch | ✗ für ein Einzelnutzer-Programm überdimensioniert (YAGNI), verletzt NFR-05 |
| **Ereignisgesteuert / Serverless** | mittel – Abläufe schwer nachvollziehbar | gut | schlecht – Cloud-Dienste nötig | hoch | ✗ keine asynchronen Ereignisse im Problem; Cloud verletzt NFR-05 und RB-06 |

## 2.2 Entscheidung

Das System wird als **Schichtenarchitektur mit drei Schichten** umgesetzt und als **ein einziger Prozess** ausgeliefert (ein „modularer Monolith“: ein Programm, intern sauber in Schichten getrennt). Details und Konsequenzen: [ADR-001](adr/ADR-001-schichtenarchitektur.md).

```mermaid
flowchart TB
    P["<b>Präsentationsschicht</b><br/>CLI"]
    L["<b>Geschäftslogikschicht</b><br/>TaskService · Domain<br/>(definiert ITaskRepository, IClock)"]
    D["<b>Datenzugriffsschicht</b><br/>JsonTaskRepository · SystemClock"]
    P -- "ruft auf über ITaskService" --> L
    L -- "ruft auf über ITaskRepository, IClock" --> D
```

## 2.3 Schichtregeln

1. **Strikte Schichtung:** Eine Schicht ruft nur die direkt darunterliegende Schicht auf. Die CLI greift **nie** direkt auf die Datei zu.
2. **Kommunikation nur über Schnittstellen:** CLI → `ITaskService`; TaskService → `ITaskRepository` und `IClock`.
3. **Abhängigkeitsumkehr:** Die Schnittstellen `ITaskRepository` und `IClock` gehören zur **Geschäftslogikschicht**. Sie legt fest, *was* sie braucht; die Datenzugriffsschicht setzt es um. Dadurch hängt die Geschäftslogik von keiner konkreten Speichertechnik ab ([ADR-004](adr/ADR-004-schnittstellen-und-dependency-injection.md)).
4. **Gemeinsames Vokabular:** Die Datentypen der Domäne (`Task`, `Priority`, `Status`) dürfen alle Schichten verwenden. Sie enthalten keine Ein-/Ausgabe und keinen Dateizugriff.
5. **Validierung an genau einer Stelle:** Fachliche Regeln (z. B. Titel 1–100 Zeichen) prüft nur die Geschäftslogik. Die CLI wandelt nur Text in Datentypen um (z. B. „18.12.2026“ in ein Datum) und meldet Formatfehler.

## 2.4 Trade-off

Wir tauschen **etwas mehr Struktur und Indirektion** (mehrere Module, Schnittstellen, Übergabe von Abhängigkeiten) gegen **hohe Testbarkeit und Änderbarkeit**.

- **Gewonnen:** Die Kernlogik ist ohne Terminal und ohne Datei testbar (QS-1); das Speicherformat ist austauschbar (QS-3).
- **Aufgegeben:** Für ein so kleines Programm ist der Code länger als bei einem einzelnen Skript. Jeder Aufruf durchläuft alle Schichten, was einen (hier vernachlässigbaren) Mehraufwand zur Laufzeit bedeutet (Kursbuch: „Overhead durch Schichtwechsel“).
- **Bewusst nicht verfolgt:** Unabhängige Skalierung oder Verteilung einzelner Teile. Sie ist für ein Einzelnutzer-Programm nicht nötig (A-01).
