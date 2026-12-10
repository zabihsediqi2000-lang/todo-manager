# 1 Produktvision und Ziele

## 1.1 Produktvision

**Problem:** Studierende und Berufstätige haben viele parallele Aufgaben mit unterschiedlicher Wichtigkeit und unterschiedlichen Fristen. Werden diese Aufgaben im Kopf, auf Zetteln oder verstreut in verschiedenen Apps verwaltet, gehen Aufgaben verloren, Fristen werden übersehen und Unwichtiges wird vor Wichtigem erledigt.

**Zielgruppe:** Einzelpersonen (z. B. Studierende), die ihre eigenen Aufgaben auf ihrem eigenen Rechner organisieren wollen, bequem im Browser oder alternativ über die Kommandozeile *(geändert durch CR-02)*.

**Nutzen:** Der To-do-Manager bündelt alle Aufgaben an einem Ort. Jede Aufgabe hat eine **Priorität**, optional eine **Frist** und einen **Status**. Der Nutzer sieht auf einen Blick, was als Nächstes zu tun ist und welche Aufgaben überfällig sind. Die Daten bleiben ausschließlich lokal auf dem eigenen Rechner; nur eine Erinnerungs-E-Mail, die der Nutzer selbst aufruft, verlässt ihn *(geändert durch CR-04)*.

## 1.2 Ziele (Zielbaum)

Notation nach Kursbuch, Kap. 2.5.3: durchgezogene Linie = **UND**-Zerlegung (alle Teilziele nötig), gestrichelte Linie = **ODER**-Zerlegung (ein Teilziel genügt), `✖ Exclude` = Zielkonflikt.

```mermaid
flowchart TD
    Z0["Z-0: Eigene Aufgaben zuverlässig im Blick behalten"]
    Z1["Z-1: Aufgaben schnell erfassen"]
    Z2["Z-2: Wichtiges zuerst erkennen"]
    Z3["Z-3: Fristen einhalten"]
    Z4["Z-4: Keine Aufgaben verlieren"]
    Z21["Z-2.1: Nach Priorität ordnen"]
    Z22["Z-2.2: Nach Frist ordnen"]
    Z31["Z-3.1: Überfällige Aufgaben hervorheben"]
    Z41["Z-4.1: Daten dauerhaft speichern"]
    Z5["Z-5: Vollständige Angaben zu jeder Aufgabe erzwingen"]

    Z0 --- Z1
    Z0 --- Z2
    Z0 --- Z3
    Z0 --- Z4
    Z2 -.- Z21
    Z2 -.- Z22
    Z3 --- Z31
    Z4 --- Z41
    Z1 -. "✖ Exclude" .- Z5
```

**Erläuterung**

- **Z-0** wird nur erreicht, wenn **alle** Teilziele Z-1 bis Z-4 erreicht werden (UND).
- **Z-2** ist erreicht, wenn der Nutzer Aufgaben **entweder** nach Priorität **oder** nach Frist ordnen kann (ODER). Beide Wege machen das Wichtigste sichtbar.
- **Zielkonflikt Z-1 ✖ Z-5:** Wenn bei jeder Aufgabe Priorität, Frist und Beschreibung Pflicht wären (Z-5), würde die Erfassung langsamer (Konflikt mit Z-1). **Auflösung:** Nur der Titel ist Pflicht; Priorität und Status erhalten Standardwerte, Frist und Beschreibung sind optional (siehe REQ-05, REQ-06, REQ-11). Z-5 wird daher **nicht** verfolgt.

Die Ziele dienen als **Begründung (Rationale)** der Epics und User Stories (Pre-Traceability, Kursbuch Kap. 2.9.1):

| Ziel | Wird unterstützt durch |
|---|---|
| Z-0 (direkt) | EP-03 (US-12: alle Angaben einer Aufgabe nachlesen), EP-05 (US-13: im Browser bedienen, CR-02) |
| Z-1 | EP-01 (US-01, US-02, US-03) |
| Z-2, Z-2.1, Z-2.2 | EP-02 (US-04), EP-03 (US-08, US-09) |
| Z-3, Z-3.1 | EP-02 (US-05, US-06), EP-03 (US-07, US-10; US-14, US-15 aus CR-03; US-16 aus CR-04) |
| Z-4, Z-4.1 | EP-04 (US-11) |
