"""Tests für den E-Mail-Versand (mail.py, CR-04, ADR-008).

Statt einer echten Verbindung bekommt ``SmtpMailer`` eine nachgebaute SMTP-Klasse, die
nur aufschreibt, was aufgerufen wurde. Kein Test sendet eine echte E-Mail.

Teststufe: Unit-Test (Testkonzept 1.2).

Entstanden am 10.12.2026 (#72, CR-04); Tests für die verständlicheren Meldungen aus #84.
"""

import smtplib

import pytest

from todo_manager.mail import MailSettings, SmtpMailer
from todo_manager.model import MailError

PASSWORD = "geheim-123"

ENV = {
    "TODO_MAIL_SERVER": "smtp.example.org",
    "TODO_MAIL_BENUTZER": "ich@example.org",
    "TODO_MAIL_PASSWORT": PASSWORD,
}


class FakeSmtp:
    """Nachgebaute SMTP-Verbindung; ``error`` wird bei ``fail_at`` geworfen."""

    instances: list["FakeSmtp"] = []

    def __init__(self, host, port, timeout=None, context=None, *, error=None, fail_at=None):
        self.host, self.port, self.timeout, self.context = host, port, timeout, context
        self.calls: list[str] = []
        self.messages = []
        self.login_data = None
        self.closed = False
        self._error, self._fail_at = error, fail_at
        FakeSmtp.instances.append(self)
        self._maybe_fail("connect")

    def _maybe_fail(self, step):
        if self._fail_at == step:
            raise self._error

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.closed = True
        return False

    def starttls(self, context=None):
        self.calls.append("starttls")
        self._maybe_fail("starttls")

    def login(self, user, password):
        self.calls.append("login")
        self.login_data = (user, password)
        self._maybe_fail("login")

    def send_message(self, message):
        self.calls.append("send")
        self.messages.append(message)


def fake(error=None, fail_at=None):
    """SMTP-Klasse, die beim Schritt ``fail_at`` den Fehler ``error`` wirft."""
    FakeSmtp.instances = []

    def factory(*args, **kwargs):
        return FakeSmtp(*args, error=error, fail_at=fail_at, **kwargs)

    return factory


def not_used(*args, **kwargs):
    raise AssertionError("falsche Verbindungsart verwendet")


# --- Einstellungen aus Umgebungsvariablen ---------------------------------------------------


def test_settings_from_env_with_defaults():
    settings = MailSettings.from_env(ENV)
    assert settings.server == "smtp.example.org"
    assert settings.port == 587
    assert settings.user == "ich@example.org"
    assert settings.recipient == "ich@example.org"  # ohne TODO_MAIL_AN an sich selbst


def test_settings_from_env_with_port_and_recipient():
    env = ENV | {"TODO_MAIL_PORT": " 465 ", "TODO_MAIL_AN": "handy@example.org"}
    settings = MailSettings.from_env(env)
    assert (settings.port, settings.recipient) == (465, "handy@example.org")


def test_missing_settings_are_named_ak_16_3():
    env = {"TODO_MAIL_SERVER": "smtp.example.org", "TODO_MAIL_PASSWORT": "  "}
    with pytest.raises(MailError) as error:
        MailSettings.from_env(env)
    assert error.value.message.startswith(
        "Mail-Einstellungen fehlen: TODO_MAIL_BENUTZER, TODO_MAIL_PASSWORT."
    )
    assert "README" in error.value.message


def test_invalid_port_is_rejected_with_example():
    with pytest.raises(
        MailError, match="Ungültiger Wert „abc“ in TODO_MAIL_PORT.*1 bis 65535, z. B. 587"
    ):
        MailSettings.from_env(ENV | {"TODO_MAIL_PORT": "abc"})


@pytest.mark.parametrize("port", ["\u00b2", "0", "65536", "-1", "5 87"])
def test_port_must_be_number_from_1_to_65535(port):
    """„²“ gilt in Python als Ziffer (isdigit), int() scheitert daran aber (Review #74)."""
    with pytest.raises(MailError, match="Ungültiger Wert .* in TODO_MAIL_PORT"):
        MailSettings.from_env(ENV | {"TODO_MAIL_PORT": port})


@pytest.mark.parametrize("name", ["TODO_MAIL_AN", "TODO_MAIL_BENUTZER", "TODO_MAIL_SERVER"])
def test_line_break_in_settings_is_rejected(name):
    """Ein Zeilenumbruch würde Kopfzeilen wie „Bcc:“ in die E-Mail schmuggeln (Review #74)."""
    value = "ich@example.org\nBcc: fremd@example.org"
    with pytest.raises(MailError, match=f"Zeilenumbruch in {name}"):
        MailSettings.from_env(ENV | {name: value})


@pytest.mark.parametrize("name", ["TODO_MAIL_BENUTZER", "TODO_MAIL_AN"])
@pytest.mark.parametrize(
    "address", ["ichexample.org", "@example.org", "ich@", "ich@@example.org", "ich @example.org"]
)
def test_address_without_valid_at_sign_is_rejected(name, address):
    """#84: Eine Adresse ohne „@“ führte erst beim Versand zu „Connection unexpectedly closed“."""
    with pytest.raises(MailError) as raised:
        MailSettings.from_env(ENV | {name: address})
    assert raised.value.message == (
        f"Ungültige Adresse „{address}“ in {name}. Erwartet wird eine vollständige "
        "Mail-Adresse, z. B. name@gmail.com."
    )


def test_valid_addresses_are_accepted():
    settings = MailSettings.from_env(
        ENV | {"TODO_MAIL_BENUTZER": "vor.name+todo@mail.example.org", "TODO_MAIL_AN": "a@b.de"}
    )
    assert (settings.user, settings.recipient) == ("vor.name+todo@mail.example.org", "a@b.de")


def test_password_is_not_shown_in_repr_req_28():
    assert PASSWORD not in repr(MailSettings.from_env(ENV))


# --- Versand ----------------------------------------------------------------------------------


def test_send_uses_starttls_before_login_req_28():
    smtp = fake()
    SmtpMailer(MailSettings.from_env(ENV), smtp=smtp, smtp_ssl=not_used).send("Betreff", "Text")
    (connection,) = FakeSmtp.instances
    assert (connection.host, connection.port, connection.timeout) == ("smtp.example.org", 587, 30)
    assert connection.calls == ["starttls", "login", "send"]
    assert connection.login_data == ("ich@example.org", PASSWORD)
    assert connection.closed


def test_send_builds_message():
    smtp = fake()
    settings = MailSettings.from_env(ENV | {"TODO_MAIL_AN": "handy@example.org"})
    SmtpMailer(settings, smtp=smtp, smtp_ssl=not_used).send("Betreff", "Hallo")
    (message,) = FakeSmtp.instances[0].messages
    assert message["From"] == "ich@example.org"
    assert message["To"] == "handy@example.org"
    assert message["Subject"] == "Betreff"
    assert message["Date"]
    assert message.get_content() == "Hallo\n"


def test_port_465_uses_ssl_connection():
    smtp_ssl = fake()
    settings = MailSettings.from_env(ENV | {"TODO_MAIL_PORT": "465"})
    SmtpMailer(settings, smtp=not_used, smtp_ssl=smtp_ssl).send("Betreff", "Text")
    (connection,) = FakeSmtp.instances
    assert connection.port == 465
    assert connection.context is not None
    assert connection.calls == ["login", "send"]


def test_recipient_property():
    mailer = SmtpMailer(MailSettings.from_env(ENV | {"TODO_MAIL_AN": "handy@example.org"}))
    assert mailer.recipient == "handy@example.org"


def test_rejected_login_gives_hint_without_password_ak_16_4():
    error = smtplib.SMTPAuthenticationError(535, b"5.7.8 Username and Password not accepted")
    smtp = fake(error, "login")
    with pytest.raises(MailError) as raised:
        SmtpMailer(MailSettings.from_env(ENV), smtp=smtp).send("Betreff", "Text")
    assert raised.value.message.startswith(
        "E-Mail konnte nicht gesendet werden: Der Mailserver hat Benutzername oder Passwort "
        "abgelehnt."
    )
    assert "App-Passwort" in raised.value.message
    assert PASSWORD not in raised.value.message
    assert "send" not in FakeSmtp.instances[0].calls


def test_server_without_encryption_is_not_used_req_28():
    smtp = fake(smtplib.SMTPNotSupportedError("STARTTLS extension not supported"), "starttls")
    with pytest.raises(MailError, match="STARTTLS extension not supported"):
        SmtpMailer(MailSettings.from_env(ENV), smtp=smtp).send("Betreff", "Text")
    assert FakeSmtp.instances[0].calls == ["starttls"]  # keine Anmeldung, kein Versand


def test_unreachable_server_gives_system_message():
    smtp = fake(OSError("getaddrinfo failed"), "connect")
    with pytest.raises(MailError) as raised:
        SmtpMailer(MailSettings.from_env(ENV), smtp=smtp).send("Betreff", "Text")
    assert raised.value.message == (
        "E-Mail konnte nicht gesendet werden über smtp.example.org:587 "
        "(Systemmeldung: getaddrinfo failed)."
    )


def test_closed_connection_names_likely_causes_without_password():
    """#84: Gmail beendete die Verbindung; die englische Systemmeldung allein half nicht."""
    smtp = fake(smtplib.SMTPServerDisconnected("Connection unexpectedly closed"), "login")
    with pytest.raises(MailError) as raised:
        SmtpMailer(MailSettings.from_env(ENV), smtp=smtp).send("Betreff", "Text")
    message = raised.value.message
    assert message.startswith(
        "E-Mail konnte nicht gesendet werden: smtp.example.org:587 hat die Verbindung beendet "
        "(Systemmeldung: Connection unexpectedly closed)."
    )
    assert "TODO_MAIL_BENUTZER" in message
    assert "App-Passwort" in message
    assert PASSWORD not in message
