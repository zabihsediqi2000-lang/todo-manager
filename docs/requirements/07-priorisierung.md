# 7 Priorisierung

## 7.1 Verfahren

Priorisiert wird mit **MoSCoW**. MoSCoW ist ein **Gruppierungsverfahren** im Sinne des Kursbuchs (Kap. 2.7.2, „Grouping“), mit vier Gruppen:

| Gruppe | Bedeutung in diesem Projekt |
|---|---|
| **Must** | Ohne diese Anforderung erfüllt das System sein Kernziel nicht. Muss in v1.0 enthalten sein. |
| **Should** | Wichtig für den Nutzen, aber das System ist auch ohne sie benutzbar. Soll in v1.0 enthalten sein. |
| **Could** | Wünschenswert; wird nur umgesetzt, wenn nach allen Must- und Should-Anforderungen Zeit bleibt. |
| **Won't** | Wird in diesem Projekt bewusst **nicht** umgesetzt (ggf. spätere Version). |

**Kriterien** (Auswahl aus Kursbuch, Kap. 2.7.2): **(N)** Nutzen für den Nutzer, **(K)** Kosten/Aufwand der Umsetzung, **(A)** technische Abhängigkeiten, **(R)** Risiko bei Nichtumsetzung.

**Reflexion zum Verfahren:** Laut Kursbuch erzwingt eine Gruppierung **keine Trade-offs**, denn theoretisch könnte alles in „Must“ landen. Um das zu vermeiden, gilt hier eine feste Regel: Must ist nur, was für das Kernziel Z-0 **zwingend** ist. Zusätzlich werden die Epics unten mit der **100-Dollar-Methode** gewichtet, die Trade-offs erzwingt und die relativen Abstände sichtbar macht.

## 7.2 Gewichtung der Epics (100-Dollar-Methode)

Durchschnitt bei 4 Epics: 100 / 4 = **25 $**.

| Epic | $ | Begründung |
|---|---|---|
| EP-01 Aufgaben erfassen und pflegen | 35 | Ohne Erfassung gibt es kein System (N, A) |
| EP-02 Aufgaben organisieren | 25 | Priorität, Frist und Status unterscheiden den Manager von einer einfachen Notiz (N) |
| EP-04 Daten sichern | 25 | Ohne dauerhafte Speicherung ist jede Erfassung nach dem Beenden verloren (R) |
| EP-03 Überblick behalten | 15 | Die Grundanzeige ist nötig, Filtern und Sortieren erhöhen den Komfort (N, K) |

**Überdurchschnittlich wichtig:** EP-01 (35 $). EP-02 und EP-04 liegen genau im Durchschnitt.

## 7.3 MoSCoW je Anforderung

### Funktionale Anforderungen

| ID | Kurzbeschreibung | Priorität | Begründung (Rationale) |
|---|---|---|---|
| REQ-01 | Aufgabe anlegen | **Must** | Kernfunktion; alle anderen Funktionen setzen bestehende Aufgaben voraus (A). |
| REQ-02 | Titel validieren | **Must** | Leere Titel machen Aufgaben unbrauchbar und die Liste unlesbar (R). |
| REQ-03 | Eindeutige ID vergeben | **Must** | Bearbeiten, Löschen und Statuswechsel adressieren Aufgaben über die ID (A). |
| REQ-04 | ID nach Anlegen anzeigen | **Must** | Der Nutzer braucht die ID für weitere Befehle; geringer Aufwand (N, K). |
| REQ-05 | Standardwerte setzen | **Must** | Löst den Zielkonflikt Z-1 ✖ Z-5: schnelles Erfassen nur mit Titel (N). |
| REQ-06 | Optionale Beschreibung | **Could** | Nützlich für Details, aber der Titel genügt für das Kernziel (N). |
| REQ-07 | Aufgabe bearbeiten | **Must** | Aufgaben ändern sich; ohne Bearbeiten müsste man löschen und neu anlegen (N). |
| REQ-08 | Unbekannte ID melden | **Must** | Verhindert unbemerkte Fehlbedienung und Datenverlust (R). |
| REQ-09 | Aufgabe löschen (mit Bestätigung) | **Must** | Ohne Löschen wächst die Liste unbegrenzt; die Bestätigung verhindert versehentliches Löschen (N, R). |
| REQ-10 | Priorität setzen | **Must** | Kern von EP-02; nötig für Ziel Z-2 (N). |
| REQ-11 | Frist setzen | **Must** | Kern von EP-02; nötig für Ziel Z-3 (N). |
| REQ-12 | Frist validieren | **Must** | Ungültige Daten würden Sortierung und Überfällig-Prüfung zerstören (R, A). |
| REQ-13 | Status ändern | **Must** | Ohne Status ist nicht erkennbar, was erledigt ist (N). |
| REQ-14 | Liste anzeigen | **Must** | Ohne Anzeige ist das System nutzlos (N, A). |
| REQ-15 | Hinweis bei leerer Liste | **Must** | Eine leere Ausgabe wäre für den Nutzer nicht von einem Fehler zu unterscheiden; Aufwand minimal (N, K). |
| REQ-16 | Filtern | **Should** | Erhöht den Überblick bei vielen Aufgaben, ist aber bei wenigen Aufgaben verzichtbar (N, K). |
| REQ-17 | Sortieren | **Should** | Unterstützt Ziel Z-2 direkt (ODER-Zerlegung: Priorität oder Frist); System bleibt ohne Sortierung benutzbar (N). |
| REQ-18 | Überfällige kennzeichnen | **Should** | Unterstützt Ziel Z-3.1; geringer Aufwand, hoher Nutzen (N, K). |
| REQ-19 | Sofort speichern | **Must** | Ohne Speichern gehen alle Daten beim Beenden verloren (R). |
| REQ-20 | Beim Start laden | **Must** | Gegenstück zu REQ-19 (A). |
| REQ-21 | Aufgabe im Detail anzeigen | **Could** | Macht die Beschreibung (REQ-06, ebenfalls Could) sichtbar; ohne REQ-06 überflüssig (A). Geringer Aufwand (K). |
| REQ-22 | Bedienung im Browser | **Must** | Entscheidung des Entwicklers (CR-02): Eine Bedienung im Browser ist für Gelegenheitsnutzer leichter als die Kommandozeile (N, vgl. NFR-03). Die Schichtenarchitektur hält den Aufwand klein: nur eine neue Präsentationskomponente (K). |
| REQ-23 | Dringende Aufgaben farbig, Frist als Text | **Should** | Entscheidung des Entwicklers (CR-03): Wer die Liste öffnet, sieht sofort, was eilt, statt Daten zu vergleichen (N). Baut auf REQ-18 auf (A). Die Frist als Text sorgt dafür, dass Farbe nie die einzige Information ist (Barrierefreiheit). |
| REQ-24 | Kennzahlen und Fortschritt | **Should** | Überblick und Motivation (N); geringer Aufwand, weil die Zahlen aus denselben Regeln wie REQ-23 entstehen (K). |
| REQ-25 | Erinnerungshinweis | **Should** | Senkt das Risiko, eine Frist zu übersehen (R); in beiden Oberflächen mit wenig Aufwand (K). |
| REQ-26 | Systembenachrichtigung | **Could** | Erinnert auch, wenn ein anderes Fenster im Vordergrund ist (N). Braucht JavaScript und die Erlaubnis des Browsers (A, [ADR-007](../architecture/adr/ADR-007-javascript-fuer-systembenachrichtigungen.md)); ohne sie bleibt REQ-25 als Erinnerung. |
| REQ-27 | Erinnerung per E-Mail | **Could** | Entscheidung des Entwicklers (CR-04): erinnert auch, wenn das Programm nicht geöffnet ist, z. B. auf dem Handy (N). Erste Übertragung von Daten an einen anderen Rechner, deshalb nur auf ausdrücklichen Aufruf und nur fällige Aufgaben (R, NFR-05). Mit `smtplib` aus der Standardbibliothek ohne neue Abhängigkeit (K). |
| REQ-28 | Fehler und Sicherheit beim Mailversand | **Could** | Gehört zu REQ-27: Ohne verständliche Meldungen und ohne Schutz des Passworts wäre die E-Mail-Erinnerung nicht vertretbar (R, NFR-04). |

EP-05 (*neu durch CR-02*) wird nicht in die 100-Dollar-Gewichtung aufgenommen, weil es keine neue Funktion bringt, sondern eine zweite Bedienung derselben Funktionen. Es ist als bewusst getroffene Entscheidung (CR-02) **Must**.

### Qualitätsanforderungen

| ID | Kurzbeschreibung | Priorität | Begründung (Rationale) |
|---|---|---|---|
| NFR-01 | Liste in ≤ 1 s bei 1.000 Aufgaben | **Should** | Bei Einzelnutzung sind 1.000 Aufgaben eine großzügige Obergrenze; mit einfacher Dateispeicherung leicht erreichbar (K). |
| NFR-02 | Kein Datenverlust bei Abbruch | **Must** | Datenverlust widerspricht direkt Ziel Z-4 (R). |
| NFR-03 | Erstnutzer in ≤ 2 min erfolgreich | **Should** | Wichtig für Akzeptanz; in der Weboberfläche müssen Formular und Beschriftungen selbsterklärend sein, in der Kommandozeile hängt viel an einer guten Hilfe-Ausgabe (N). |
| NFR-04 | Verständliche Fehlermeldungen | **Must** | Ohne Hinweis auf die richtige Eingabe bleibt der Nutzer stecken (N); Voraussetzung für NFR-03 (A). |
| NFR-05 | Keine Übertragung an andere Rechner | **Must** | Persönliche Aufgaben sind private Daten; Versprechen der Produktvision (R). Einzige Ausnahme seit CR-04: die ausdrücklich aufgerufene E-Mail-Erinnerung. |
| NFR-06 | ≥ 80 % Testabdeckung der Kernlogik | **Must** | Projektaufgabe verlangt Unit-Tests; hohe Abdeckung senkt das Fehlerrisiko (R). |
| NFR-07 | Linter ohne Fehler | **Must** | Projektaufgabe verlangt einen festgelegten Coding-Standard (RB-04). |
| NFR-08 | Windows und Linux | **Could** | Entwicklung erfolgt unter Windows; Linux-Lauffähigkeit ist mit Python wahrscheinlich, wird aber nur bei Zeit geprüft (K). *Nachtrag 08.12.2026: Seit #28 prüft die CI beide Systeme bei jedem Push.* |

## 7.4 Won't (bewusst ausgeschlossen)

| Funktion | Begründung |
|---|---|
| Erinnerungen bei geschlossenem Programm | Erfordern einen dauerhaft laufenden Hintergrundprozess oder einen Eintrag in der Aufgabenplanung des Betriebssystems; zu aufwendig im Zeitrahmen (K). *(geändert durch CR-03: Erinnerungen bei geöffnetem Programm sind jetzt REQ-25 und REQ-26; bisher: „Erinnerungen / Benachrichtigungen“)* Die E-Mail-Erinnerung (REQ-27, CR-04) läuft nur, wenn der Nutzer `todo erinnern --mail` selbst in die Aufgabenplanung einträgt; einen eigenen Hintergrunddienst gibt es weiterhin nicht. Die Erinnerung per E-Mail stand am 10.12.2026 kurz als Won't in dieser Liste (#70) und wurde am selben Tag durch CR-04 umgesetzt. |
| Mehrere Nutzer, Anmeldung | Widerspricht der Annahme A-01; kein Nutzen für die Zielgruppe (N). |
| Synchronisation zwischen Geräten | Erfordert Netzwerk und Server; widerspricht NFR-05 (R). |
| Wiederkehrende Aufgaben | Komplexe Datums-Logik; geringer Nutzen im Verhältnis zum Aufwand (K). |
| Eigenes Desktop-Programm mit Fenstern | Durch CR-02 wird im Browser bedient (RB-05). Ein zusätzliches Fenster-Programm brächte keinen weiteren Nutzen (K). *(geändert durch CR-02; bisher: „Grafische Oberfläche“)* |
