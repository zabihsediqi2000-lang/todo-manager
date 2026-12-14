# ADR-004: Schnittstellen und Dependency Injection für Speicher und Uhr

| Feld | Inhalt |
|---|---|
| **Status** | Akzeptiert (07.12.2026); Nachtrag zu CR-04 (10.12.2026), durch CR-05 (14.12.2026) gegenstandslos |
| **Entscheidungsebene** | Integrationsansatz (wie die Komponenten zusammenarbeiten) |
| **Betrifft** | NFR-06, QS-1, QS-3, REQ-18 |

## Kontext

Die Geschäftslogik (`TaskService`) braucht zwei Dinge von außen:

1. **Speicher:** Aufgaben laden und speichern.
2. **Aktuelles Datum:** um zu entscheiden, ob eine Aufgabe überfällig ist (REQ-18).

Würde der `TaskService` die JSON-Datei und `date.today()` **direkt** verwenden, dann:

- bräuchte jeder Unit-Test eine echte Datei, und
- hinge das Testergebnis vom Tag ab, an dem der Test läuft. Ein Test für „überfällig“ wäre heute grün und in einer Woche rot.

Das verletzt QS-1. Außerdem müsste beim Wechsel auf SQLite die Logik geändert werden (verletzt QS-3).

## Entscheidung

1. Die Geschäftslogikschicht **definiert zwei Schnittstellen**: `ITaskRepository` (`load`, `save`) und `IClock` (`today`). Sie werden in Python als `typing.Protocol` umgesetzt.
2. Der `TaskService` erhält konkrete Objekte für diese Schnittstellen **im Konstruktor** (Dependency Injection per Konstruktor): `TaskService(repository, clock)`.
3. Nur der Einstiegspunkt `__main__.py` (**Composition Root**) erzeugt die echten Objekte `JsonTaskRepository` und `SystemClock`.
4. Tests übergeben **Attrappen**: ein `InMemoryTaskRepository` (Liste im Speicher) und eine `FixedClock` (festes Datum).

Weil die Schnittstellen zur Geschäftslogik gehören und die Datenzugriffsschicht sie umsetzt, zeigt die Abhängigkeit **von unten nach oben**: Abhängigkeitsumkehr (Dependency Inversion Principle).

**Nachtrag zu CR-04 (10.12.2026)**, *gegenstandslos seit CR-05 (14.12.2026): Der Mailversand ist wieder entfernt, `IMailer` gibt es nicht mehr.* Für den Mailversand wurde dasselbe Muster angewendet: Die Geschäftslogik definiert eine dritte Schnittstelle `IMailer` (`recipient`, `send`), umgesetzt von `SmtpMailer`, im Test von `FakeMailer` ([ADR-008](ADR-008-e-mail-mit-smtplib.md)). Abweichend von Punkt 2 bekommt der `TaskService` den Mailer nicht im Konstruktor, sondern nur beim Aufruf `send_reminder(mailer)`: Nur dieser eine Ablauf braucht ihn, und fehlende Mail-Einstellungen sollen keinen anderen Befehl stören. Die Composition Root übergibt der CLI dafür eine Fabrik (`mailer_factory`), die den `SmtpMailer` erst bei `todo erinnern --mail` erzeugt.

**Betrachtete Alternativen**

| Alternative | Warum verworfen |
|---|---|
| **Direkter Zugriff** auf Datei und `date.today()` im Service | nicht isoliert testbar; Speicherwechsel ändert die Logik |
| **Monkeypatching im Test** (z. B. `date.today` zur Laufzeit ersetzen) | funktioniert, ist aber versteckt und fehleranfällig; die Abhängigkeit bleibt im Entwurf unsichtbar |
| **Abstrakte Basisklassen** (`abc.ABC`) statt `Protocol` | ebenfalls möglich; Attrappen müssten aber von der Basisklasse erben. `Protocol` ist leichter: Jede Klasse mit passenden Methoden passt. |
| **DI-Framework** (z. B. `dependency-injector`) | für drei Objekte unnötig; zusätzliche Abhängigkeit (YAGNI) |

## Konsequenzen

**Positiv**

- + Unit-Tests der Logik laufen ohne Datei und mit frei wählbarem Datum: schnell und reproduzierbar (QS-1, NFR-06).
- + Speicherformat austauschbar: Ein `SqliteTaskRepository` müsste nur `load`/`save` umsetzen und in `__main__.py` eingesetzt werden (QS-3).
- + Die Abhängigkeiten sind im Konstruktor sichtbar; man sieht sofort, was der Service braucht.

**Negativ**

- − Mehr Bausteine: zwei Schnittstellen, eine zusätzliche Uhr-Klasse und Test-Attrappen, die gepflegt werden müssen.
- − Indirektion: Beim Lesen des Codes ist nicht sofort sichtbar, welche Implementierung zur Laufzeit verwendet wird; man muss in `__main__.py` nachsehen.
- − `Protocol` wird zur Laufzeit nicht geprüft. Passt eine Klasse nicht, fällt das erst bei der Typprüfung oder im Test auf.
- − Die Attrappen können vom echten Verhalten abweichen (z. B. beim atomaren Speichern). Deshalb braucht es zusätzlich **Integrationstests** mit echter Datei.
