"""HTML-Seiten der Weboberfläche (Komponente „Web“, Präsentationsschicht, CR-02).

Jede Funktion erzeugt eine vollständige HTML-Seite als Text. Alle Werte, die vom
Nutzer stammen (Titel, Beschreibung, Eingaben), werden mit ``html.escape`` maskiert,
damit eingegebener HTML-Code nie ausgeführt wird. Die Seiten brauchen kein JavaScript;
die Datei ``erinnerung.js`` ergänzt nur die Systembenachrichtigung (ADR-007).

Warum getrennt von ``web.py``? ``web.py`` entscheidet, *welche* Seite kommt; dieses Modul
entscheidet nur, *wie* sie aussieht. So lässt sich das Aussehen ändern, ohne die Abläufe
anzufassen (Trennung der Zuständigkeiten).

Warum HTML als Text statt einer Vorlagen-Bibliothek (z. B. Jinja2)? Keine Zusatzbibliothek
nötig (ADR-006). Die Sicherheit kommt von ``escape`` an jeder Stelle mit Nutzereingaben.

Entstanden am 08.12.2026 (#26, v0.3). Später ergänzt: Frist als Textfeld TT.MM.JJJJ statt
Datumsfeld des Browsers (#62), Farben, Haken, Kennzahlen und Erinnerung (CR-03, #68).
"""

# Typangaben wie „int | None“ werden erst bei Bedarf ausgewertet (übliche Python-Praxis)
from __future__ import annotations

# Standardbibliothek: escape = HTML-Sonderzeichen unschädlich machen (Schutz vor
# eingeschleustem Code), urlencode = Adressen bauen, date/Iterable/Mapping = Typangaben
from collections.abc import Iterable, Mapping
from datetime import date
from html import escape
from urllib.parse import urlencode

# Aus dem Modell: Grenzwerte für die Formularfelder, Aufzählungen und Klassen zum Anzeigen
from todo_manager.model import (
    DATE_EXAMPLE,
    MAX_DESCRIPTION_LENGTH,
    MAX_TITLE_LENGTH,
    Priority,
    SortKey,
    Status,
    Task,
    TaskInfo,
    TaskOverview,
    Urgency,
)
from todo_manager.model import format_date as _format_date

# Dieselben Zeichen wie in der Kommandozeile, damit beide Oberflächen gleich wirken
MISSING = "–"
OVERDUE_MARK = "ÜBERFÄLLIG"

# Klassen für die farbigen Kennzeichen in style.css
_PRIORITY_CLASS = {Priority.HIGH: "hoch", Priority.MEDIUM: "mittel", Priority.LOW: "niedrig"}
_STATUS_CLASS = {Status.OPEN: "offen", Status.IN_PROGRESS: "arbeit", Status.DONE: "erledigt"}
_SORT_LABELS = {"": "ID", SortKey.DUE.value: "Frist", SortKey.PRIORITY.value: "Priorität"}
# Zeilenfarbe nach Dringlichkeit (REQ-23): rot = fällig, gelb = bald fällig
_URGENCY_CLASS = {
    Urgency.OVERDUE: "dringend",
    Urgency.DUE_TODAY: "dringend",
    Urgency.DUE_SOON: "bald",
    Urgency.NONE: "",
}
# Deutsche Namen für das ausgeschriebene Datum oben auf der Seite
_WEEKDAYS = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
_MONTHS = (
    "Januar", "Februar", "März", "April", "Mai", "Juni",
    "Juli", "August", "September", "Oktober", "November", "Dezember",
)  # fmt: skip


def format_date(value: date | None) -> str:
    """Datum als TT.MM.JJJJ (REQ-11), fehlendes Datum als „–“."""
    return _format_date(value) if value is not None else MISSING


def long_date(value: date) -> str:
    """Datum ausgeschrieben, z. B. „Donnerstag, 10. Dezember 2026“.

    Eigene Namenslisten statt ``strftime("%A")``: Dessen Sprache hängt vom System ab.
    """
    return f"{_WEEKDAYS[value.weekday()]}, {value.day}. {_MONTHS[value.month - 1]} {value.year}"


def relative_due(days: int) -> str:
    """Frist relativ zu heute als Text (REQ-23), z. B. „morgen“ oder „seit 5 Tagen“."""
    # Negativ = Frist vorbei, 0 = heute, positiv = Frist kommt noch
    if days < -1:
        return f"seit {-days} Tagen"
    if days == -1:
        return "seit 1 Tag"
    if days == 0:
        return "heute"
    if days == 1:
        return "morgen"
    return f"in {days} Tagen"


# --- Grundgerüst ----------------------------------------------------------------------


def page(title: str, content: str) -> str:
    """Vollständige HTML-Seite mit Kopfzeile, Stylesheet und Erinnerungsskript (ADR-007).

    Das Skript ist auf jeder Seite eingebunden, damit die Benachrichtigung auch kommt,
    während man eine Aufgabe bearbeitet. ``defer`` lädt es, ohne die Seite aufzuhalten.
    """
    # lang="de" sorgt dafür, dass Screenreader deutsch vorlesen; viewport für Handys
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · To-do-Manager</title>
<link rel="stylesheet" href="/static/style.css">
<script src="/static/erinnerung.js" defer></script>
</head>
<body>
<header class="kopf">
  <a class="marke" href="/"><span class="logo" aria-hidden="true">✓</span> To-do-Manager</a>
</header>
<main class="inhalt">
{content}
</main>
</body>
</html>
"""


def _notice(text: str | None, kind: str) -> str:
    """Hinweisbox für Erfolg oder Fehler; ``role`` lässt Screenreader sie vorlesen."""
    if not text:
        return ""
    # Fehler werden sofort vorgelesen (alert), Erfolge höflich nach dem Rest (status)
    role = "alert" if kind == "fehler" else "status"
    return f'<div class="hinweis {kind}" role="{role}">{escape(text)}</div>'


def _options(values: Iterable[tuple[str, str]], selected: str) -> str:
    """``<option>``-Liste; der Eintrag mit dem Wert ``selected`` ist ausgewählt."""
    return "".join(
        f'<option value="{escape(value)}"{" selected" if value == selected else ""}>'
        f"{escape(label)}</option>"
        for value, label in values
    )


# Farbiges Kennzeichen für die Priorität; die Farbe kommt aus style.css
def _priority_badge(priority: Priority) -> str:
    return f'<span class="badge prio-{_PRIORITY_CLASS[priority]}">{priority.value}</span>'


# Farbiges Kennzeichen für den Status
def _status_badge(status: Status) -> str:
    return f'<span class="badge status-{_STATUS_CLASS[status]}">{status.value}</span>'


def _due_html(info: TaskInfo) -> str:
    """Frist als TT.MM.JJJJ mit relativer Angabe; „ÜBERFÄLLIG“ wenn überfällig (REQ-18, REQ-23).

    Bei erledigten Aufgaben fehlt die relative Angabe: „seit 5 Tagen“ wäre dort irreführend.
    """
    # Datum, dahinter klein „in 2 Tagen“ o. Ä., bei Überfälligkeit ein rotes Kennzeichen
    text = escape(format_date(info.task.due))
    if info.days_until_due is not None and info.task.status is not Status.DONE:
        text += f' <span class="relativ">{relative_due(info.days_until_due)}</span>'
    if info.is_overdue:
        return f'{text} <span class="badge ueberfaellig">{OVERDUE_MARK}</span>'
    return text


def _check_mark(status: Status) -> str:
    """Grüner Haken vor erledigten Aufgaben, sonst ein leerer Kreis (REQ-23, AK-14.5)."""
    if status is Status.DONE:
        return '<span class="haken" role="img" aria-label="erledigt">✓</span>'
    return '<span class="kreis" aria-hidden="true"></span>'


# Zahl mit passender Einzahl oder Mehrzahl, z. B. „1 Aufgabe“ / „2 Aufgaben“
def _plural(count: int, singular: str, plural: str) -> str:
    return f"{count} {singular if count == 1 else plural}"


def reminder_text(overview: TaskOverview) -> str:
    """Erinnerungstext (REQ-25, AK-15.1), z. B. „2 Aufgaben brauchen dich heute: …“."""
    subject = _plural(overview.due, "Aufgabe braucht", "Aufgaben brauchen")
    return (
        f"{subject} dich heute: {overview.overdue} überfällig, {overview.due_today} heute fällig."
    )


# --- Formularfelder (Anlegen und Bearbeiten) --------------------------------------------


def _task_fields(values: Mapping[str, str]) -> str:
    """Eingabefelder für Titel, Beschreibung, Priorität und Frist."""
    # Dieselben Grenzen wie im Modell (maxlength), damit der Browser schon beim Tippen
    # bremst. Geprüft wird trotzdem im Modell, denn Browser-Prüfungen lassen sich umgehen.
    # Die Frist ist ein Textfeld, kein Datumsfeld: siehe parse_due in web.py (#62).
    priorities = _options(((p.value, p.value) for p in Priority), values.get("prioritaet", ""))
    description = escape(values.get("beschreibung", ""))
    return f"""
  <label class="feld breit">Titel
    <input name="titel" required maxlength="{MAX_TITLE_LENGTH}"
           value="{escape(values.get("titel", ""))}" placeholder="z. B. Steuer abgeben">
  </label>
  <label class="feld">Priorität
    <select name="prioritaet">{priorities}</select>
  </label>
  <label class="feld">Frist (TT.MM.JJJJ)
    <input name="frist" inputmode="numeric" maxlength="10" autocomplete="off"
           value="{escape(values.get("frist", ""))}" placeholder="z. B. {DATE_EXAMPLE}">
  </label>
  <label class="feld ganz">Beschreibung
    <textarea name="beschreibung" rows="2" maxlength="{MAX_DESCRIPTION_LENGTH}"
              placeholder="Notizen zur Aufgabe (optional)">{description}</textarea>
  </label>"""


# --- Seiten ------------------------------------------------------------------------------


def list_page(
    items: list[TaskInfo],
    overview: TaskOverview,
    filters: Mapping[str, str],
    form: Mapping[str, str],
    success: str | None = None,
    error: str | None = None,
) -> str:
    """Startseite: Überblick, neue Aufgabe, Filter, Liste (UC-01, UC-05, UC-07, UC-08, UC-10).

    Args:
        items: Anzuzeigende Aufgaben, bereits gefiltert und sortiert.
        overview: Kennzahlen und fällige Aufgaben über alle Aufgaben (REQ-24, REQ-25).
        filters: Aktuelle Filter- und Sortierwerte (``status``, ``prioritaet``, ``sortieren``).
        form: Eingaben im Formular „Neue Aufgabe“, z. B. nach einem Fehler.
        success: Erfolgsmeldung, z. B. „Aufgabe 3 angelegt.“
        error: Fehlermeldung, z. B. zu einem ungültigen Titel.
    """
    # Die Seite besteht aus vier Teilen: Meldung, Überblick (Kennzahlen), Formular
    # „Neue Aufgabe“ und die Liste mit Filtern. Jeder Teil wird einzeln gebaut.
    status_filter = filters.get("status", "")
    priority_filter = filters.get("prioritaet", "")
    sort = filters.get("sortieren", "")
    has_filter = bool(status_filter or priority_filter)

    # Teil „Neue Aufgabe“: Formular, Priorität „mittel“ vorausgewählt
    new_form = f"""
<section class="karte">
  <h1>Neue Aufgabe</h1>
  {_notice(error, "fehler")}
  <form method="post" action="/aufgaben" class="raster">
    {_task_fields({"prioritaet": Priority.MEDIUM.value, **form})}
    <div class="aktionen ganz"><button class="knopf primaer" type="submit">Anlegen</button></div>
  </form>
</section>"""

    # Teil „Filter“: drei Auswahlfelder, jeweils mit „alle“ als erster Möglichkeit
    status_options = _options([("", "alle"), *((s.value, s.value) for s in Status)], status_filter)
    priority_options = _options(
        [("", "alle"), *((p.value, p.value) for p in Priority)], priority_filter
    )
    sort_options = _options(_SORT_LABELS.items(), sort)
    filter_form = f"""
  <form method="get" action="/" class="filter">
    <label class="feld">Status <select name="status">{status_options}</select></label>
    <label class="feld">Priorität <select name="prioritaet">{priority_options}</select></label>
    <label class="feld">Sortieren nach <select name="sortieren">{sort_options}</select></label>
    <div class="aktionen">
      <button class="knopf" type="submit">Anwenden</button>
      <a class="knopf leise" href="/">Zurücksetzen</a>
    </div>
  </form>"""

    if items:
        # Aktive Filter merken, damit man nach „Setzen“ wieder dieselbe Ansicht sieht
        back = {k: v for k, v in filters.items() if v}
        rows = "".join(_list_row(info, back) for info in items)
        listing = f"""
  <table class="tabelle">
    <thead><tr><th>ID</th><th>Titel</th><th>Priorität</th><th>Frist</th><th>Status</th>
    <th><span class="unsichtbar">Aktionen</span></th></tr></thead>
    <tbody>{rows}</tbody>
  </table>"""
    else:
        empty = "Keine Aufgaben passend zum Filter." if has_filter else "Keine Aufgaben vorhanden."
        listing = f'<p class="leer">{empty}</p>'

    # Anzahl der angezeigten Aufgaben neben der Überschrift
    count = f'<span class="anzahl">{len(items)}</span>' if items else ""
    tasks = f"""
<section class="karte">
  <h2>Aufgaben {count}</h2>
  {filter_form}
  {listing}
</section>"""
    # Alle Teile in dieser Reihenfolge zu einer Seite zusammensetzen
    content = _notice(success, "erfolg") + _overview_html(overview) + new_form + tasks
    return page("Aufgaben", content)


def _overview_html(overview: TaskOverview) -> str:
    """Datum, Erinnerung und Kennzahlen über der Liste (REQ-24, REQ-25, REQ-26)."""
    # Vier Kacheln: Offen, Fällig (rot), Bald fällig (gelb), Erledigt (grün)
    tiles = "".join(
        f'<div class="kachel {kind}"><span class="zahl">{value}</span>'
        f'<span class="bezeichnung">{label}</span></div>'
        for kind, value, label in (
            ("", overview.open, "Offen"),
            ("rot" if overview.due else "", overview.due, "Fällig"),
            ("gelb" if overview.due_soon else "", overview.due_soon, "Bald fällig"),
            ("gruen", f"{overview.done} / {overview.total}", "Erledigt"),
        )
    )
    # Fortschrittsbalken „erledigt von allen“; ohne Aufgaben keiner
    progress = (
        f'<progress class="fortschritt" value="{overview.done}" max="{overview.total}" '
        f'aria-label="Erledigt: {overview.done} von {overview.total}"></progress>'
        if overview.total
        else ""
    )
    return f"""
<section class="ueberblick">
  <p class="datum">{long_date(overview.today)}</p>
  {_reminder_html(overview)}
  <div class="kacheln">{tiles}</div>
  {progress}
  <div class="benachrichtigung">
    <button class="knopf klein" type="button" id="erinnerung-aktivieren" hidden>
      🔔 Erinnerungen am Computer aktivieren</button>
    <p class="tipp" id="erinnerung-zustand" hidden></p>
  </div>
</section>"""


def _reminder_html(overview: TaskOverview) -> str:
    """Erinnerungshinweis mit den fälligen Aufgaben, nur wenn es welche gibt (AK-15.2)."""
    if not overview.due:
        return ""
    # Je fällige Aufgabe ein Link zur Detailseite
    links = "".join(
        f'<li><a class="faellig-link" href="/aufgaben/{info.task.id}">'
        f"{escape(info.task.title)}</a> "
        f'<span class="relativ">{relative_due(info.days_until_due or 0)}</span></li>'
        for info in overview.due_tasks
    )
    return f"""
  <div class="erinnerung" role="status">
    <p class="erinnerung-text"><span class="glocke" aria-hidden="true">🔔</span>
      {reminder_text(overview)}</p>
    <ul class="faellig-liste">{links}</ul>
  </div>"""


def _list_row(info: TaskInfo, back: Mapping[str, str]) -> str:
    """Eine Tabellenzeile mit Statuswechsel direkt in der Liste (UC-04)."""
    task = info.task
    # Auswahlfeld mit dem aktuellen Status vorausgewählt
    statuses = _options(((s.value, s.value) for s in Status), task.status.value)
    hidden = "".join(
        f'<input type="hidden" name="zurueck_{escape(k)}" value="{escape(v)}">'
        for k, v in back.items()
    )
    # Zeilenfarbe: erledigt = grüner Streifen, sonst rot/gelb nach Dringlichkeit (CR-03)
    css_class = "erledigt" if task.status is Status.DONE else _URGENCY_CLASS[info.urgency]
    row_class = f' class="{css_class}"' if css_class else ""
    # Haken oder Kreis, dann der Titel als Link zur Detailseite
    title_link = f'{_check_mark(task.status)}<a href="/aufgaben/{task.id}">{escape(task.title)}</a>'
    return f"""
    <tr{row_class}>
      <td class="id" data-label="ID">{task.id}</td>
      <td class="titel" data-label="Titel">{title_link}</td>
      <td data-label="Priorität">{_priority_badge(task.priority)}</td>
      <td data-label="Frist">{_due_html(info)}</td>
      <td data-label="Status">
        <form method="post" action="/aufgaben/{task.id}/status" class="inline">
          {hidden}
          <select name="status" aria-label="Status von Aufgabe {task.id}">{statuses}</select>
          <button class="knopf klein" type="submit">Setzen</button>
        </form>
      </td>
      <td class="zeilen-aktionen">
        <a class="knopf klein leise" href="/aufgaben/{task.id}/bearbeiten">Bearbeiten</a>
        <a class="knopf klein gefahr" href="/aufgaben/{task.id}/loeschen">Löschen</a>
      </td>
    </tr>"""


def detail_page(info: TaskInfo, success: str | None = None) -> str:
    """Alle Felder einer Aufgabe, fehlende Werte als „–“ (UC-09, REQ-21)."""
    task = info.task
    # Feldname und Wert; Texte des Nutzers immer mit escape (Schutz vor eingeschleustem HTML)
    fields = [
        ("ID", str(task.id)),
        ("Titel", escape(task.title)),
        ("Beschreibung", escape(task.description) if task.description else MISSING),
        ("Priorität", _priority_badge(task.priority)),
        ("Frist", _due_html(info)),
        ("Status", _status_badge(task.status)),
    ]
    # Als Definitionsliste: Feldname links, Wert rechts
    rows = "".join(f"<dt>{label}</dt><dd>{value}</dd>" for label, value in fields)
    content = f"""
{_notice(success, "erfolg")}
<section class="karte">
  <h1>Aufgabe {task.id}</h1>
  <dl class="details">{rows}</dl>
  <div class="aktionen">
    <a class="knopf primaer" href="/aufgaben/{task.id}/bearbeiten">Bearbeiten</a>
    <a class="knopf gefahr" href="/aufgaben/{task.id}/loeschen">Löschen</a>
    <a class="knopf leise" href="/">Zur Liste</a>
  </div>
</section>"""
    return page(f"Aufgabe {task.id}", content)


def edit_page(task_id: int, values: Mapping[str, str], error: str | None = None) -> str:
    """Formular zum Ändern einer Aufgabe; leere Frist entfernt die Frist (UC-02, REQ-11)."""
    content = f"""
<section class="karte">
  <h1>Aufgabe {task_id} bearbeiten</h1>
  {_notice(error, "fehler")}
  <form method="post" action="/aufgaben/{task_id}/bearbeiten" class="raster">
    {_task_fields(values)}
    <p class="tipp ganz">Frist leeren, um sie zu entfernen.</p>
    <div class="aktionen ganz">
      <button class="knopf primaer" type="submit">Speichern</button>
      <a class="knopf leise" href="/aufgaben/{task_id}">Abbrechen</a>
    </div>
  </form>
</section>"""
    return page(f"Aufgabe {task_id} bearbeiten", content)


def task_form_values(task: Task) -> dict[str, str]:
    """Werte einer Aufgabe für das Bearbeiten-Formular (Frist als TT.MM.JJJJ, #62)."""
    return {
        "titel": task.title,
        "beschreibung": task.description,
        "prioritaet": task.priority.value,
        # Keine Frist = leeres Feld
        "frist": _format_date(task.due) if task.due is not None else "",
    }


def delete_page(task: Task) -> str:
    """Rückfrage vor dem Löschen mit Titel der Aufgabe (UC-03, REQ-09)."""
    # Eigene Bestätigungsseite statt eines JavaScript-Dialogs: funktioniert ohne Skript
    # und entspricht der Rückfrage „(j/n)“ der Kommandozeile
    content = f"""
<section class="karte schmal">
  <h1>Aufgabe löschen?</h1>
  <p>Aufgabe {task.id} „{escape(task.title)}“ wirklich löschen?
     Das lässt sich nicht rückgängig machen.</p>
  <form method="post" action="/aufgaben/{task.id}/loeschen" class="aktionen">
    <button class="knopf gefahr voll" type="submit">Ja, löschen</button>
    <a class="knopf leise" href="/">Abbrechen</a>
  </form>
</section>"""
    return page("Aufgabe löschen", content)


def error_page(title: str, message: str) -> str:
    """Fehlerseite, z. B. für eine unbekannte ID (REQ-08) oder eine beschädigte Datei."""
    content = f"""
<section class="karte schmal">
  <h1>{escape(title)}</h1>
  {_notice(message, "fehler")}
  <div class="aktionen"><a class="knopf primaer" href="/">Zur Liste</a></div>
</section>"""
    return page(title, content)


def list_url(filters: Mapping[str, str], **message: str) -> str:
    """Adresse der Liste mit den gegebenen Filtern und optionaler Meldung."""
    # urlencode maskiert Sonderzeichen, damit „in Bearbeitung“ als Adresse gültig bleibt
    params = {k: v for k, v in filters.items() if v} | message
    return "/" + (f"?{urlencode(params)}" if params else "")
