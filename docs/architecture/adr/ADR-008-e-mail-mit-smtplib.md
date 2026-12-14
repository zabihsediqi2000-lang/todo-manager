# ADR-008: E-Mail-Erinnerung mit `smtplib`, Zugangsdaten aus Umgebungsvariablen

> **Aufgehoben am 14.12.2026 durch [CR-05](../../change-request.md#cr-05-erinnerung-per-e-mail-entfernen).** Die Erinnerung per E-Mail ist nicht mehr Teil des Systems; `mail.py` und der Befehl `todo erinnern` sind entfernt. Dieser ADR bleibt als Nachweis der damaligen Entscheidung erhalten (siehe [Architektur-Übersicht](../README.md): ADRs werden nicht gelöscht).

| Feld | Inhalt |
|---|---|
| **Status** | Aufgehoben (14.12.2026) durch [CR-05](../../change-request.md#cr-05-erinnerung-per-e-mail-entfernen); vorher akzeptiert (10.12.2026) durch [CR-04](../../change-request.md#cr-04-erinnerung-per-e-mail) |
| **Entscheidungsebene** | Technologie-Stack, Sicherheitsmaßnahmen |
| **Betrifft** | REQ-27, REQ-28, NFR-05, NFR-06, NFR-08, RB-06 |

## Kontext

Durch CR-04 soll der To-do-Manager per E-Mail an fällige Aufgaben erinnern, auch wenn weder die Kommandozeile noch die Weboberfläche geöffnet ist (REQ-27). Das ist die erste Funktion, die Daten an einen anderen Rechner sendet (NFR-05). Dafür sind drei Fragen zu entscheiden:

1. Womit wird die E-Mail gesendet?
2. Wo liegen die Zugangsdaten des Mail-Kontos?
3. Wer startet die Erinnerung, wenn das Programm nicht läuft?

## Entscheidung

1. **Versand mit `smtplib` aus der Python-Standardbibliothek.** Die Klasse `SmtpMailer` (Datei `mail.py`, Datenzugriffs-/Infrastrukturschicht) baut die Verbindung auf: bei Port 465 direkt verschlüsselt (`SMTP_SSL`), sonst mit `STARTTLS`. Eine unverschlüsselte Verbindung wird abgelehnt (REQ-28).
2. **Zugangsdaten nur aus Umgebungsvariablen** des Nutzers: `TODO_MAIL_SERVER`, `TODO_MAIL_PORT` (Standard 587), `TODO_MAIL_BENUTZER`, `TODO_MAIL_PASSWORT`, `TODO_MAIL_AN` (Standard: der Benutzer selbst). Das Passwort steht damit in keiner Datei des Projekts, also nie auf GitHub, und wird in keiner Meldung ausgegeben.
3. **Kein eigener Hintergrunddienst.** Der Befehl `todo erinnern --mail` sendet einmal und endet. Wer täglich erinnert werden will, trägt ihn selbst in die Windows-Aufgabenplanung bzw. `cron` ein (Anleitung in der README).
4. Der **Inhalt** der E-Mail entsteht in der Geschäftslogik (`TaskService.send_reminder`), die den Versand nur über die Schnittstelle `IMailer` kennt (ADR-004). In den Tests ersetzt eine Attrappe den echten Versand: **Kein Test sendet eine echte E-Mail.**

**Betrachtete Alternativen**

| Alternative | Vorteile | Warum verworfen |
|---|---|---|
| Passwort in einer Konfigurationsdatei im Projekt | einfach einzurichten | Gefahr, dass die Datei committet wird und das Passwort öffentlich auf GitHub steht |
| Passwort in der Anmeldeinformationsverwaltung von Windows über das Paket `keyring` | Passwort verschlüsselt gespeichert | erste Laufzeitabhängigkeit von PyPI; unter Linux zusätzlich ein Schlüsselbund-Dienst nötig (NFR-08) |
| Passwort als Befehlsoption (`--passwort …`) | keine Einrichtung nötig | steht im Klartext in der Befehlshistorie und in der Aufgabenplanung |
| Versand über die Web-Schnittstelle eines Anbieters (z. B. Gmail-API) | moderne Anmeldung ohne Passwort | an einen Anbieter gebunden, eigene Registrierung, zusätzliche Pakete |
| Eigener Hintergrunddienst, der täglich sendet | keine Einrichtung der Aufgabenplanung | Programm müsste dauerhaft laufen; widerspricht der Won't-Entscheidung „Erinnerungen bei geschlossenem Programm“ (Priorisierung 7.4) |

## Konsequenzen

**Positiv**

- + Keine neue Abhängigkeit: `smtplib`, `ssl` und `email` gehören zur Standardbibliothek (RB-06).
- + Funktioniert mit jedem Mail-Anbieter, der SMTP anbietet, unter Windows und Linux (NFR-08).
- + Das Passwort kann nicht versehentlich ins Repository gelangen.
- + Die Geschäftslogik bleibt ohne Netzwerk testbar; `SmtpMailer` selbst wird mit einer nachgebauten `smtplib`-Klasse geprüft (NFR-06).

**Negativ**

- − Aufgabentitel verlassen den Rechner und liegen danach beim Mail-Anbieter. Deshalb nur auf ausdrücklichen Aufruf und nur fällige Aufgaben (NFR-05).
- − Umgebungsvariablen sind auf dem eigenen Rechner **im Klartext** gespeichert und für alle Programme des Nutzers lesbar. Bei Gmail ist deshalb ein eigenes **App-Passwort** zu verwenden, das man jederzeit widerrufen kann, nicht das Konto-Passwort.
- − Die Einrichtung (Variablen, Aufgabenplanung, bei Gmail zusätzlich Zwei-Faktor-Anmeldung und App-Passwort) muss der Nutzer selbst vornehmen.
- − Ob eine echte E-Mail ankommt, prüft nur der manuelle Test M-09.
