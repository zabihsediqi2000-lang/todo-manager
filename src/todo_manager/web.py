"""Weboberfläche des To-do-Managers (Komponente „Web“, Präsentationsschicht, CR-02).

Zweite Präsentationskomponente neben der Kommandozeile. Sie nutzt denselben
``TaskService`` und ändert nichts an Geschäftslogik und Datenzugriff (ADR-001, ADR-006).

Aufbau:

* ``WebInterface`` ordnet eine Anfrage (Methode, Adresse, Formular) einer Seite zu und
  ruft den ``TaskService`` auf. Es kennt kein Netzwerk und ist deshalb ohne Server testbar.
* ``make_server`` verbindet ``WebInterface`` mit ``http.server`` aus der
  Standardbibliothek. Der Server lauscht nur auf ``127.0.0.1`` (NFR-05).

Gestartet wird über ``web_main.main`` (Composition Root für ``todo-web``).

Warum eine Weboberfläche? Wunsch im Change Request CR-02: Aufgaben auch mit der Maus
verwalten. Weil die Schichten getrennt sind, kam sie dazu, ohne dass Service, Modell oder
Speicherung geändert werden mussten – das zeigt, dass die Architektur trägt.

Warum ``http.server`` statt Flask/Django? Keine Zusatzbibliothek, kleiner Umfang, und der
Server ist nur für eine Person auf dem eigenen Rechner gedacht (ADR-006).

Entstanden am 08.12.2026 (#26, v0.3). Später ergänzt: Threads gegen hängende Verbindungen
(#49), exklusiver Port unter Windows (#45), Datumseingabe als TT.MM.JJJJ (#62), Farben,
Kennzahlen und Erinnerungen (CR-03, #68), Prüfungen aus der Gesamtdurchsicht (#74).
"""

# Typangaben wie „int | None“ werden erst bei Bedarf ausgewertet (übliche Python-Praxis)
from __future__ import annotations

# Standardbibliothek: http.server = Webserver, urllib = Adressen zerlegen, json = Daten für
# erinnerung.js, threading/socket = gleichzeitige Verbindungen und Port, resources = eigene Dateien
import json
import re
import socket
import sys
import threading
from collections.abc import Callable, Mapping
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import date
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer, ThreadingHTTPServer
from importlib import resources
from urllib.parse import parse_qs, urlsplit

# Eigene Bausteine: die HTML-Seiten, das Modell und der Service
from todo_manager import web_views as views
from todo_manager.model import (
    Priority,
    SortKey,
    Status,
    StorageError,
    TaskNotFoundError,
    TodoError,
    ValidationError,
    parse_date,
)
from todo_manager.service import TaskService

# Nur der eigene Rechner kann die Seite öffnen, niemand im Netzwerk (NFR-05, ADR-006)
HOST = "127.0.0.1"
# Standard-Adresse ist http://127.0.0.1:8000/
DEFAULT_PORT = 8000
MAX_BODY_BYTES = 64 * 1024  # Obergrenze für ein Formular; schützt vor riesigen Eingaben
# Verbindungen, über die nichts kommt, nach 30 Sekunden schließen (#49)
IDLE_TIMEOUT_SECONDS = 30

_ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")

# Namen der Filter in der Adresse, z. B. /?status=offen&sortieren=frist
_FILTER_KEYS = ("status", "prioritaet", "sortieren")
# Dateiendung → Inhaltstyp, damit der Browser CSS und JavaScript richtig erkennt
_STATIC_TYPES = {"css": "text/css; charset=utf-8", "js": "text/javascript; charset=utf-8"}

# Sicherheits-Header: nur eigene Dateien laden, nicht in fremde Seiten einbetten.
# script-src und connect-src erlauben nur die eigene Datei erinnerung.js und deren
# Abfrage von /erinnerungen; eingebetteter Code bleibt verboten (ADR-007).
_SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'none'; style-src 'self'; script-src 'self'; connect-src 'self'; "
        "img-src 'self'; form-action 'self'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    # „no-referrer“ ließe den Browser „Origin: null“ senden; die Prüfung unten braucht den Origin
    "Referrer-Policy": "same-origin",
}


@dataclass(frozen=True)
class Response:
    """Antwort auf eine Anfrage.

    Attributes:
        status: HTTP-Statuscode, z. B. 200 oder 303.
        body: Inhalt (HTML, CSS, JavaScript oder JSON) als Text.
        content_type: MIME-Typ des Inhalts.
        headers: Weitere Header, z. B. ``Location`` bei einer Weiterleitung.
    """

    # Statuscode, Inhalt, Inhaltstyp (Standard: HTML) und weitere Kopfzeilen
    status: int
    body: str = ""
    content_type: str = "text/html; charset=utf-8"
    headers: dict[str, str] = field(default_factory=dict)


def _redirect(location: str) -> Response:
    """Weiterleitung nach einem POST (Post/Redirect/Get), damit „Neu laden“ nichts doppelt."""
    return Response(HTTPStatus.SEE_OTHER, headers={"Location": location})


def parse_due(text: str) -> date | None:
    """Wandelt die Frist aus dem Formular um; leer bedeutet „keine Frist“ (REQ-11, REQ-12).

    Das Formular fragt TT.MM.JJJJ ab, wie die Kommandozeile. Ein Datumsfeld des Browsers
    (``type=date``) wird bewusst nicht verwendet: Sein Format hängt von der Spracheinstellung
    des Browsers ab, und im Benutzbarkeitstest wurden dadurch Tag und Monat vertauscht (#62).
    JJJJ-MM-TT wird weiterhin angenommen, z. B. aus noch offenen alten Seiten.

    Raises:
        ValidationError: Wenn der Text kein gültiges Kalenderdatum ist; mit Beispiel.
    """
    # Leerzeichen am Rand entfernen; leeres Feld = keine Frist
    text = text.strip()
    if not text:
        return None
    # Altes Format JJJJ-MM-TT versuchen; klappt es nicht, weiter mit TT.MM.JJJJ
    if _ISO_DATE.fullmatch(text):
        with suppress(ValueError):
            return date.fromisoformat(text)
    return parse_date(text)  # TT.MM.JJJJ wie in der Kommandozeile, sonst dieselbe Meldung


class WebInterface:
    """Setzt die Use Cases im Browser um: eine Anfrage rein, eine Seite raus.

    Args:
        service: Anwendungslogik, an die alle Use Cases weitergegeben werden.
    """

    def __init__(self, service: TaskService) -> None:
        self._service = service
        # Routentabelle: Methode + Adresse → Methode, die die Seite erzeugt. Die Zahl in
        # der Adresse (z. B. /aufgaben/3) wird als ID übergeben. Ändern geht nur per POST,
        # damit ein bloßes Öffnen eines Links nie etwas verändert.
        self._routes: list[tuple[str, re.Pattern[str], Callable[..., Response]]] = [
            ("GET", re.compile(r"/"), self._show_list),
            ("GET", re.compile(r"/static/(style\.css|erinnerung\.js)"), self._static_file),
            ("GET", re.compile(r"/erinnerungen"), self._reminders),
            ("POST", re.compile(r"/aufgaben"), self._create),
            ("GET", re.compile(r"/aufgaben/([0-9]+)"), self._show_details),
            ("GET", re.compile(r"/aufgaben/([0-9]+)/bearbeiten"), self._show_edit),
            ("POST", re.compile(r"/aufgaben/([0-9]+)/bearbeiten"), self._edit),
            ("POST", re.compile(r"/aufgaben/([0-9]+)/status"), self._change_status),
            ("GET", re.compile(r"/aufgaben/([0-9]+)/loeschen"), self._confirm_delete),
            ("POST", re.compile(r"/aufgaben/([0-9]+)/loeschen"), self._delete),
        ]

    def handle(self, method: str, target: str, form: Mapping[str, str] | None = None) -> Response:
        """Beantwortet eine Anfrage.

        Args:
            method: ``GET`` oder ``POST``.
            target: Pfad mit Abfrageteil, z. B. ``/?status=offen``.
            form: Felder eines abgeschickten Formulars (nur bei ``POST``).

        Returns:
            Die Antwort. Fachliche Fehler werden zu einer Fehlerseite, nie zu einem Absturz.
        """
        # Schritt 1: Adresse zerlegen in Pfad (/aufgaben/3) und Abfrage (?status=offen)
        parts = urlsplit(target)
        query = {key: values[0] for key, values in parse_qs(parts.query).items()}
        allowed_methods = set()
        # Schritt 2: passende Route in der Tabelle suchen
        for route_method, pattern, action in self._routes:
            match = pattern.fullmatch(parts.path)
            if match is None:
                continue
            allowed_methods.add(route_method)
            if route_method != method:
                continue
            # Schritt 3: Teile der Adresse (z. B. die ID 3) als Argumente übergeben und ausführen
            args = [int(group) if group.isdigit() else group for group in match.groups()]
            try:
                return action(*args, query=query, form=form or {})
            # Fachliche Fehler werden zu einer Fehlerseite mit passendem HTTP-Status,
            # genau wie die Kommandozeile sie an einer Stelle ausgibt (NFR-04)
            except TaskNotFoundError as error:
                page = views.error_page("Nicht gefunden", error.message)
                return Response(HTTPStatus.NOT_FOUND, page)
            except StorageError as error:
                page = views.error_page("Datendatei nicht lesbar", error.message)
                return Response(HTTPStatus.INTERNAL_SERVER_ERROR, page)
            except TodoError as error:
                return Response(HTTPStatus.BAD_REQUEST, views.error_page("Fehler", error.message))
        # Adresse gibt es, aber nicht für diese Methode (z. B. GET auf /aufgaben)
        if allowed_methods:
            page = views.error_page("Nicht erlaubt", "Diese Aktion ist hier nicht möglich.")
            return Response(
                HTTPStatus.METHOD_NOT_ALLOWED, page, headers={"Allow": ", ".join(allowed_methods)}
            )
        # Keine Route passt: Seite gibt es nicht (404)
        page = views.error_page("Seite nicht gefunden", f"Die Seite {parts.path} gibt es nicht.")
        return Response(HTTPStatus.NOT_FOUND, page)

    # --- Liste und Anlegen (UC-01, UC-05, UC-07, UC-08) -----------------------------------

    def _show_list(self, *, query: Mapping[str, str], form: Mapping[str, str]) -> Response:
        # Startseite: Liste mit Filtern aus der Adresse und ggf. Erfolgsmeldung
        return self._list_response(query, {}, self._success_message(query), None)

    def _create(self, *, query: Mapping[str, str], form: Mapping[str, str]) -> Response:
        try:
            # Formularfelder lesen, umwandeln und an den Service geben
            task = self._service.create_task(
                form.get("titel", ""),
                form.get("beschreibung", ""),
                Priority.from_text(form.get("prioritaet") or Priority.MEDIUM.value),
                parse_due(form.get("frist", "")),
            )
        except ValidationError as error:
            # Formular mit den Eingaben erneut zeigen, damit nichts neu getippt werden muss
            return self._list_response({}, form, None, error.message, HTTPStatus.BAD_REQUEST)
        # Erfolg: zurück zur Liste mit der Meldung „Aufgabe n angelegt.“
        return _redirect(views.list_url({}, erfolg="angelegt", id=str(task.id)))

    def _list_response(
        self,
        query: Mapping[str, str],
        form: Mapping[str, str],
        success: str | None,
        error: str | None,
        status: int = HTTPStatus.OK,
    ) -> Response:
        # Filter stehen in der Adresse (?status=offen), damit man sie als Lesezeichen
        # speichern und mit „Zurück“ wiederfinden kann
        filters = {key: query.get(key, "") for key in _FILTER_KEYS}
        # Gefilterte Aufgaben und die Kennzahlen holen, dann die Seite bauen
        items = self._service.list_tasks(
            Status.from_text(filters["status"]) if filters["status"] else None,
            Priority.from_text(filters["prioritaet"]) if filters["prioritaet"] else None,
            SortKey(filters["sortieren"]) if filters["sortieren"] in _sort_values() else None,
        )
        overview = self._service.get_overview()
        page = views.list_page(items, overview, filters, form, success, error)
        return Response(status, page)

    def _success_message(self, query: Mapping[str, str]) -> str | None:
        """Meldung nach einer Weiterleitung; nur feste Texte, nie Text aus der Adresse."""
        # Sicherheit: Ein fremder Link wie ?erfolg=<script> kann keinen eigenen Text
        # einschleusen, weil nur die festen Texte unten angezeigt werden
        kind, raw_id = query.get("erfolg"), query.get("id", "")
        # Ohne gültige ID keine Meldung
        if not raw_id.isdigit():
            return None
        task_id = int(raw_id)
        messages = {
            "angelegt": f"Aufgabe {task_id} angelegt.",
            "geaendert": f"Aufgabe {task_id} geändert.",
            "geloescht": f"Aufgabe {task_id} gelöscht.",
        }
        # Beim Status steht der neue Wert in der Meldung, deshalb aktuell nachsehen
        if kind == "status":
            try:
                status = self._service.get_task(task_id).status.value
            except TaskNotFoundError:
                return None
            return f"Status von Aufgabe {task_id}: {status}."
        return messages.get(kind or "")

    # --- Details und Bearbeiten (UC-09, UC-02) ----------------------------------------------

    def _show_details(
        self, task_id: int, *, query: Mapping[str, str], form: Mapping[str, str]
    ) -> Response:
        # Detailseite einer Aufgabe, ggf. mit „geändert“-Meldung
        success = self._success_message({**query, "id": str(task_id)})
        return Response(
            HTTPStatus.OK, views.detail_page(self._service.get_task_info(task_id), success)
        )

    def _show_edit(
        self, task_id: int, *, query: Mapping[str, str], form: Mapping[str, str]
    ) -> Response:
        # Formular mit den aktuellen Werten vorausfüllen
        values = views.task_form_values(self._service.get_task(task_id))
        return Response(HTTPStatus.OK, views.edit_page(task_id, values))

    def _edit(self, task_id: int, *, query: Mapping[str, str], form: Mapping[str, str]) -> Response:
        self._service.get_task(task_id)  # unbekannte ID → 404 statt Formularfehler (REQ-08)
        try:
            # Alle Felder aus dem Formular übernehmen; das Formular schickt immer alle
            due = parse_due(form.get("frist", ""))
            self._service.update_task(
                task_id,
                title=form.get("titel", ""),
                description=form.get("beschreibung", ""),
                priority=Priority.from_text(form.get("prioritaet", "")),
                due=due,
                clear_due=due is None,  # leeres Fristfeld im Formular = Frist entfernen
            )
        except ValidationError as error:
            page = views.edit_page(task_id, form, error.message)
            return Response(HTTPStatus.BAD_REQUEST, page)
        # Erfolg: zur Detailseite mit Meldung
        return _redirect(f"/aufgaben/{task_id}?erfolg=geaendert")

    # --- Status und Löschen (UC-04, UC-03) --------------------------------------------------

    def _change_status(
        self, task_id: int, *, query: Mapping[str, str], form: Mapping[str, str]
    ) -> Response:
        # Neuen Status aus dem Auswahlfeld setzen
        self._service.change_status(task_id, Status.from_text(form.get("status", "")))
        # Nach dem Statuswechsel zurück zur Liste mit denselben Filtern wie vorher
        back = {key: form.get(f"zurueck_{key}", "") for key in _FILTER_KEYS}
        return _redirect(views.list_url(back, erfolg="status", id=str(task_id)))

    def _confirm_delete(
        self, task_id: int, *, query: Mapping[str, str], form: Mapping[str, str]
    ) -> Response:
        # Erst eine Rückfrage-Seite zeigen; gelöscht wird erst beim Absenden (POST)
        return Response(HTTPStatus.OK, views.delete_page(self._service.get_task(task_id)))

    def _delete(
        self, task_id: int, *, query: Mapping[str, str], form: Mapping[str, str]
    ) -> Response:
        # Bestätigt: löschen und zur Liste mit Meldung
        self._service.delete_task(task_id)
        return _redirect(views.list_url({}, erfolg="geloescht", id=str(task_id)))

    # --- Erinnerungen für die Systembenachrichtigung (UC-10, REQ-26, ADR-007) -------------

    def _reminders(self, *, query: Mapping[str, str], form: Mapping[str, str]) -> Response:
        """Fällige Aufgaben als JSON für ``erinnerung.js``; die Regel bleibt im Service."""
        overview = self._service.get_overview()
        # Datum und je fällige Aufgabe ID, Titel, Art und Frist
        data = {
            "datum": overview.today.isoformat(),
            "faellig": [
                {
                    "id": info.task.id,
                    "titel": info.task.title,
                    "art": info.urgency.value,
                    "frist": views.format_date(info.task.due),
                }
                for info in overview.due_tasks
            ],
        }
        # Als JSON senden; no-store, damit der Browser immer den aktuellen Stand holt
        body = json.dumps(data, ensure_ascii=False)
        return Response(
            HTTPStatus.OK,
            body,
            "application/json; charset=utf-8",
            headers={"Cache-Control": "no-store"},
        )

    # --- Eigene Dateien (Stylesheet, Erinnerungsskript) ---------------------------------------

    def _static_file(
        self, name: str, *, query: Mapping[str, str], form: Mapping[str, str]
    ) -> Response:
        """Liefert eine der beiden Dateien aus ``static``; andere Namen lässt die Route nicht zu."""
        # Datei aus dem installierten Paket lesen und mit passendem Typ senden
        content = resources.files("todo_manager").joinpath(f"static/{name}").read_text("utf-8")
        return Response(HTTPStatus.OK, content, _STATIC_TYPES[name.rsplit(".", 1)[1]])


def _sort_values() -> set[str]:
    # Alle erlaubten Sortierwerte, z. B. {"frist", "prioritaet"}
    return {key.value for key in SortKey}


# --- Anbindung an http.server --------------------------------------------------------------


def make_server(web: WebInterface, port: int = DEFAULT_PORT) -> HTTPServer:
    """Erzeugt den Webserver auf ``127.0.0.1``; Port 0 wählt einen freien Port.

    Jede Verbindung bekommt einen eigenen Thread. Browser öffnen Verbindungen oft
    vorsorglich, ohne gleich etwas zu schicken; ohne Threads würde der Server auf eine
    solche leere Verbindung warten und keine andere Anfrage mehr beantworten (#49).
    Die eigentliche Bearbeitung (``WebInterface.handle``) läuft trotzdem nacheinander,
    geschützt durch eine Sperre. So können zwei gleichzeitige Änderungen sich beim Laden
    und Speichern der Datei nicht gegenseitig überschreiben (ADR-006).

    Raises:
        OSError: Wenn der Port schon belegt ist.
    """
    # Sperre: immer nur ein Thread gleichzeitig in WebInterface.handle
    handle_lock = threading.Lock()

    # http.server erzeugt für jede Anfrage ein Objekt dieser Klasse
    class Handler(BaseHTTPRequestHandler):
        """Übersetzt zwischen HTTP und ``WebInterface``."""

        timeout = IDLE_TIMEOUT_SECONDS  # leere Verbindungen nach einer Weile schließen

        def do_GET(self) -> None:  # noqa: N802 (Name von http.server vorgegeben)
            """Beantwortet eine GET-Anfrage."""
            self._dispatch("GET")

        def do_POST(self) -> None:  # noqa: N802 (Name von http.server vorgegeben)
            """Beantwortet eine POST-Anfrage (abgeschicktes Formular)."""
            self._dispatch("POST")

        def _dispatch(self, method: str) -> None:
            # Prüfung 1: Ist die Längenangabe gültig?
            length = self._content_length()
            if length is None:
                page = views.error_page("Fehlerhafte Anfrage", "Die Längenangabe ist ungültig.")
                self.close_connection = True  # Inhalt nicht lesbar: Verbindung beenden
                self._send(Response(HTTPStatus.BAD_REQUEST, page))
                return
            # Prüfung 2: Kommt die Anfrage von unserer eigenen Seite?
            if not self._is_own_origin(method):
                self._discard_body(length)
                page = views.error_page("Abgelehnt", "Anfrage von einer fremden Seite abgelehnt.")
                self._send(Response(HTTPStatus.FORBIDDEN, page))
                return
            form: dict[str, str] = {}
            # Prüfung 3: Formular nicht zu groß? Dann Formular lesen
            if method == "POST":
                if length > MAX_BODY_BYTES:
                    self._discard_body(length)
                    page = views.error_page("Zu groß", "Die Eingabe ist zu groß.")
                    self._send(Response(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, page))
                    return
                raw = self.rfile.read(length).decode("utf-8", errors="replace")
                form = {
                    key: values[0] for key, values in parse_qs(raw, keep_blank_values=True).items()
                }
            # Immer nur eine Anfrage gleichzeitig an die Datei (laden → ändern → speichern)
            with handle_lock:
                response = web.handle(method, self.path, form)
            self._send(response)

        def _content_length(self) -> int | None:
            """Länge des Inhalts; ``None``, wenn die Angabe keine Zahl ab 0 ist.

            Ohne diese Prüfung führte „Content-Length: abc“ zu einem Absturz des Threads und
            ein negativer Wert dazu, dass bis zum Abbruch der Verbindung gelesen wurde.
            """
            # Fehlt die Angabe, gilt 0; nur ASCII-Ziffern sind gültig
            text = (self.headers.get("Content-Length") or "0").strip()
            return int(text) if text.isascii() and text.isdigit() else None

        def _discard_body(self, length: int) -> None:
            """Liest einen zu großen Inhalt ungenutzt weg, damit der Browser die Antwort sieht.

            Ohne das bricht Windows die Verbindung ab, bevor die Fehlerseite ankommt.
            """
            # Höchstens 100-mal die Grenze lesen, damit niemand den Server endlos beschäftigt
            remaining = min(length, 100 * MAX_BODY_BYTES)
            while remaining > 0:
                chunk = self.rfile.read(min(MAX_BODY_BYTES, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
            self.close_connection = True

        def _is_own_origin(self, method: str) -> bool:
            """Schutz vor fremden Webseiten (DNS-Rebinding, Cross-Site Request Forgery)."""
            # Erlaubt sind nur unsere eigenen Adressen 127.0.0.1:Port und localhost:Port
            port = self.server.server_address[1]
            own = {f"{HOST}:{port}", f"localhost:{port}"}
            if self.headers.get("Host") not in own:
                return False
            # Bei POST muss auch der Absender (Origin) eine eigene Adresse sein
            origin = self.headers.get("Origin")
            return method == "GET" or origin is None or origin in {f"http://{h}" for h in own}

        def _send(self, response: Response) -> None:
            # Statuszeile, Kopfzeilen (inklusive Sicherheits-Header) und Inhalt senden
            body = response.body.encode("utf-8")
            self.send_response(response.status)
            self.send_header("Content-Type", response.content_type)
            self.send_header("Content-Length", str(len(body)))
            for name, value in {**_SECURITY_HEADERS, **response.headers}.items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            """Keine Zeile pro Anfrage im Terminal."""

    # Server auf 127.0.0.1 und dem gewünschten Port erzeugen
    return _ExclusiveHTTPServer((HOST, port), Handler)


class _ExclusiveHTTPServer(ThreadingHTTPServer):
    """``ThreadingHTTPServer``, der seinen Port allein belegt, auch unter Windows (#45).

    ``HTTPServer`` setzt ``SO_REUSEADDR``. Unter Linux erlaubt das nur, einen gerade
    beendeten Port sofort wieder zu öffnen. Unter Windows dürfen damit aber mehrere
    Prozesse denselben Port öffnen: Ein zweiter ``todo-web`` startet dann ohne die Meldung
    „Port belegt“, und Windows verteilt die Anfragen beliebig auf beide. Deshalb wird
    der Port unter Windows mit ``SO_EXCLUSIVEADDRUSE`` exklusiv geöffnet.
    """

    allow_reuse_address = sys.platform != "win32"

    def server_bind(self) -> None:
        """Bindet den Port; unter Windows exklusiv."""
        if sys.platform == "win32":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()
