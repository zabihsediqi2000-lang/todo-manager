"""E-Mail-Versand für die Erinnerung (Komponente „SmtpMailer“, Datenzugriff/Infrastruktur, CR-04).

Setzt die Schnittstelle ``IMailer`` aus ``service.py`` mit ``smtplib`` aus der
Standardbibliothek um (ADR-008). Die Zugangsdaten kommen nur aus Umgebungsvariablen und
stehen deshalb in keiner Datei des Projekts. Gesendet wird nur verschlüsselt: über Port 465
direkt mit SSL, sonst mit STARTTLS. Das Passwort erscheint in keiner Meldung (REQ-28).
"""

from __future__ import annotations

import smtplib
import ssl
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from email.message import EmailMessage
from email.utils import formatdate
from typing import Any

from todo_manager.model import MailError

ENV_SERVER = "TODO_MAIL_SERVER"
ENV_PORT = "TODO_MAIL_PORT"
ENV_USER = "TODO_MAIL_BENUTZER"
ENV_PASSWORD = "TODO_MAIL_PASSWORT"
ENV_RECIPIENT = "TODO_MAIL_AN"

DEFAULT_PORT = 587  # Port für STARTTLS
SSL_PORT = 465  # Port für eine von Anfang an verschlüsselte Verbindung
TIMEOUT_SECONDS = 30
_HINT = "Einrichtung: README, Abschnitt „Erinnerung per E-Mail“."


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
            MailError: Wenn Pflichtangaben fehlen (mit deren Namen) oder der Port keine Zahl ist.
        """
        values = {name: env.get(name, "").strip() for name in (ENV_SERVER, ENV_USER, ENV_PASSWORD)}
        missing = [name for name, value in values.items() if not value]
        if missing:
            raise MailError(f"Mail-Einstellungen fehlen: {', '.join(missing)}. {_HINT}")
        port_text = env.get(ENV_PORT, "").strip() or str(DEFAULT_PORT)
        if not port_text.isdigit():
            raise MailError(
                f"Ungültiger Wert „{port_text}“ in {ENV_PORT}. Erwartet wird eine Zahl, "
                f"z. B. {DEFAULT_PORT} oder {SSL_PORT}."
            )
        user = values[ENV_USER]
        return cls(
            server=values[ENV_SERVER],
            port=int(port_text),
            user=user,
            password=values[ENV_PASSWORD],
            recipient=env.get(ENV_RECIPIENT, "").strip() or user,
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
        message = EmailMessage()
        message["From"] = settings.user
        message["To"] = settings.recipient
        message["Subject"] = subject
        message["Date"] = formatdate(localtime=True)
        message.set_content(body)
        context = ssl.create_default_context()
        try:
            if settings.port == SSL_PORT:
                connection = self._smtp_ssl(
                    settings.server, settings.port, timeout=TIMEOUT_SECONDS, context=context
                )
            else:
                connection = self._smtp(settings.server, settings.port, timeout=TIMEOUT_SECONDS)
            with connection:
                if settings.port != SSL_PORT:
                    # Ohne Verschlüsselung wird nicht weitergemacht (REQ-28)
                    connection.starttls(context=context)
                connection.login(settings.user, settings.password)
                connection.send_message(message)
        except smtplib.SMTPAuthenticationError:
            raise MailError(
                "E-Mail konnte nicht gesendet werden: Der Mailserver hat Benutzername oder "
                "Passwort abgelehnt. Bei Gmail wird ein App-Passwort gebraucht. " + _HINT
            ) from None
        except (smtplib.SMTPException, OSError) as error:
            raise MailError(
                f"E-Mail konnte nicht gesendet werden über {settings.server}:{settings.port} "
                f"(Systemmeldung: {error})."
            ) from None
