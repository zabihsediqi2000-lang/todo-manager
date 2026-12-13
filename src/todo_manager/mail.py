"""E-Mail-Versand für die Erinnerung (Komponente „SmtpMailer“, Datenzugriff/Infrastruktur, CR-04).

Setzt die Schnittstelle ``IMailer`` aus ``service.py`` mit ``smtplib`` aus der
Standardbibliothek um (ADR-008). Die Zugangsdaten kommen nur aus Umgebungsvariablen und
stehen deshalb in keiner Datei des Projekts. Gesendet wird nur verschlüsselt: über Port 465
direkt mit SSL, sonst mit STARTTLS. Das Passwort erscheint in keiner Meldung (REQ-28).

Warum Umgebungsvariablen? Das Repository ist öffentlich. Ein Passwort in einer Datei des
Projekts könnte versehentlich hochgeladen werden (ADR-008, Alternativen).

Aufbau: ``MailSettings.from_env`` (Einstellungen lesen und prüfen) → ``SmtpMailer.send``
(Verbindung aufbauen, verschlüsseln, anmelden, senden, Fehler übersetzen).

Entstanden am 10.12.2026 (#72, CR-04). Verständlichere Meldungen bei falscher Adresse
und beendeter Verbindung nach dem ersten echten Versuch (#84).
"""

# Typangaben wie „int | None“ werden erst bei Bedarf ausgewertet (übliche Python-Praxis)
from __future__ import annotations

# Standardbibliothek: smtplib = Mailserver ansprechen, ssl = Verschlüsselung,
# EmailMessage/formatdate = E-Mail zusammenbauen, dataclass = Klasse für die Einstellungen
import smtplib
import ssl
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from email.message import EmailMessage
from email.utils import formatdate
from typing import Any

# Die einzige Fehlerklasse, die nach außen geht
from todo_manager.model import MailError

# Namen der Umgebungsvariablen (Einrichtung: README, Abschnitt „Erinnerung per E-Mail“)
ENV_SERVER = "TODO_MAIL_SERVER"
ENV_PORT = "TODO_MAIL_PORT"
ENV_USER = "TODO_MAIL_BENUTZER"
ENV_PASSWORD = "TODO_MAIL_PASSWORT"
ENV_RECIPIENT = "TODO_MAIL_AN"

DEFAULT_PORT = 587  # Port für STARTTLS
SSL_PORT = 465  # Port für eine von Anfang an verschlüsselte Verbindung
TIMEOUT_SECONDS = 30  # ohne Grenze würde das Programm bei Netzproblemen ewig warten
MAX_PORT = 65535
_HINT = "Einrichtung: README, Abschnitt „Erinnerung per E-Mail“."


def _looks_like_address(text: str) -> bool:
    """Grobe Prüfung: genau ein „@“ mit Text davor und danach, kein Leerzeichen."""
    # Am ersten „@“ teilen: Teil davor, das „@“ selbst, Teil danach
    local, at, domain = text.partition("@")
    return (
        bool(at and local and domain) and "@" not in domain and not any(c.isspace() for c in text)
    )


@dataclass(frozen=True)
class MailSettings:
    """Mail-Einstellungen (Glossar), gelesen aus Umgebungsvariablen.

    Attributes:
        server: Name des SMTP-Servers, z. B. ``smtp.gmail.com``.
        port: Port; 465 = SSL, sonst STARTTLS.
        user: Benutzername beim Mailserver, zugleich Absender.
        password: Passwort; ``repr=False``, damit es in keiner Ausgabe auftaucht.
        recipient: Empfänger der Erinnerung.
    """

    # Die fünf Einstellungen; repr=False versteckt das Passwort bei jeder Ausgabe des Objekts
    server: str
    port: int
    user: str
    password: str = field(repr=False)
    recipient: str

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> MailSettings:
        """Liest die Einstellungen; ``TODO_MAIL_PORT`` und ``TODO_MAIL_AN`` sind optional.

        Args:
            env: Umgebungsvariablen, z. B. ``os.environ``.

        Raises:
            MailError: Wenn Pflichtangaben fehlen (mit deren Namen), der Port keine Zahl von
                1 bis 65535 ist, eine Adresse kein „@“ hat oder ein Wert einen Zeilenumbruch
                enthält.
        """
        # Schritt 1: alle fünf Werte lesen, Leerzeichen am Rand entfernen
        names = (ENV_SERVER, ENV_PORT, ENV_USER, ENV_PASSWORD, ENV_RECIPIENT)
        values = {name: env.get(name, "").strip() for name in names}
        # Schritt 2: Pflichtangaben da? Alle fehlenden auf einmal nennen (NFR-04)
        missing = [name for name in (ENV_SERVER, ENV_USER, ENV_PASSWORD) if not values[name]]
        if missing:
            raise MailError(f"Mail-Einstellungen fehlen: {', '.join(missing)}. {_HINT}")
        # Schritt 3: Ein Zeilenumbruch in Adresse oder Server würde die Kopfzeilen
        # der E-Mail verändern
        broken = [name for name, value in values.items() if "\n" in value or "\r" in value]
        if broken:
            raise MailError(f"Zeilenumbruch in {', '.join(broken)} ist nicht erlaubt. {_HINT}")
        # Schritt 4: Absender und Empfänger müssen wie eine Mail-Adresse aussehen
        for name in (ENV_USER, ENV_RECIPIENT):
            # Ohne „@“ bricht der Server die Verbindung ohne verständlichen Grund ab (#84)
            if values[name] and not _looks_like_address(values[name]):
                raise MailError(
                    f"Ungültige Adresse „{values[name]}“ in {name}. Erwartet wird eine "
                    f"vollständige Mail-Adresse, z. B. name@gmail.com."
                )
        # Schritt 5: Port prüfen; ohne Angabe 587
        port_text = values[ENV_PORT] or str(DEFAULT_PORT)
        # isdecimal statt isdigit: „²“ ist eine Ziffer, aber keine Zahl für int()
        if not (port_text.isascii() and port_text.isdecimal() and 1 <= int(port_text) <= MAX_PORT):
            raise MailError(
                f"Ungültiger Wert „{port_text}“ in {ENV_PORT}. Erwartet wird eine Zahl von 1 "
                f"bis {MAX_PORT}, z. B. {DEFAULT_PORT} oder {SSL_PORT}."
            )
        # Schritt 6: alles gültig, Einstellungen zurückgeben
        return cls(
            server=values[ENV_SERVER],
            port=int(port_text),
            user=values[ENV_USER],
            password=values[ENV_PASSWORD],
            # Ohne eigenen Empfänger schickt man sich die Erinnerung selbst
            recipient=values[ENV_RECIPIENT] or values[ENV_USER],
        )


class SmtpMailer:
    """Sendet E-Mails über SMTP, nur verschlüsselt (ADR-008).

    Args:
        settings: Mail-Einstellungen.
        smtp: Klasse für STARTTLS-Verbindungen; im Test durch eine Attrappe ersetzbar.
        smtp_ssl: Klasse für SSL-Verbindungen; im Test durch eine Attrappe ersetzbar.
    """

    def __init__(
        self,
        settings: MailSettings,
        smtp: Callable[..., Any] = smtplib.SMTP,
        smtp_ssl: Callable[..., Any] = smtplib.SMTP_SSL,
    ) -> None:
        # Die SMTP-Klassen sind austauschbar, damit kein Test eine echte E-Mail sendet
        self._settings = settings
        self._smtp = smtp
        self._smtp_ssl = smtp_ssl

    @property
    def recipient(self) -> str:
        """Adresse, an die die Erinnerung geht."""
        return self._settings.recipient

    def send(self, subject: str, body: str) -> None:
        """Sendet eine Text-E-Mail an den Empfänger.

        Raises:
            MailError: Wenn Verbindung, Verschlüsselung, Anmeldung oder Versand scheitern.
        """
        settings = self._settings
        # 1. Nachricht zusammenbauen (nur Text, keine Beschreibung der Aufgaben, NFR-05)
        message = EmailMessage()
        # Absender, Empfänger, Betreff und Datum als Kopfzeilen; danach der Text
        message["From"] = settings.user
        message["To"] = settings.recipient
        message["Subject"] = subject
        message["Date"] = formatdate(localtime=True)
        message.set_content(body)
        # 2. Sichere Standardeinstellungen: Zertifikat des Servers wird geprüft
        context = ssl.create_default_context()
        try:
            # 3. Verbindung: Port 465 sofort verschlüsselt, sonst erst offen und dann STARTTLS
            if settings.port == SSL_PORT:
                connection = self._smtp_ssl(
                    settings.server, settings.port, timeout=TIMEOUT_SECONDS, context=context
                )
            else:
                connection = self._smtp(settings.server, settings.port, timeout=TIMEOUT_SECONDS)
            with connection:  # schließt die Verbindung in jedem Fall wieder
                if settings.port != SSL_PORT:
                    # Ohne Verschlüsselung wird nicht weitergemacht (REQ-28)
                    connection.starttls(context=context)
                # Anmelden und die Nachricht übergeben
                connection.login(settings.user, settings.password)
                connection.send_message(message)
        # 4. Technische Fehler in deutsche Meldungen mit Hinweis übersetzen (NFR-04).
        #    „from None“ blendet den englischen Traceback aus; das Passwort steht in keiner
        #    Meldung (REQ-28). Die Reihenfolge ist wichtig: speziellere Fehler zuerst.
        except smtplib.SMTPAuthenticationError:
            raise MailError(
                "E-Mail konnte nicht gesendet werden: Der Mailserver hat Benutzername oder "
                "Passwort abgelehnt. Bei Gmail wird ein App-Passwort gebraucht. " + _HINT
            ) from None
        except smtplib.SMTPServerDisconnected as error:
            raise MailError(
                f"E-Mail konnte nicht gesendet werden: {settings.server}:{settings.port} hat die "
                f"Verbindung beendet (Systemmeldung: {error}). Bitte Adresse in {ENV_USER} und "
                f"Passwort in {ENV_PASSWORD} prüfen; bei Gmail wird ein App-Passwort gebraucht. "
                + _HINT
            ) from None
        except (smtplib.SMTPException, OSError) as error:
            raise MailError(
                f"E-Mail konnte nicht gesendet werden über {settings.server}:{settings.port} "
                f"(Systemmeldung: {error})."
            ) from None
