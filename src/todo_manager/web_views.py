"""HTML-Seiten der Weboberfläche (Komponente „Web“, Präsentationsschicht, CR-02).

Jede Funktion erzeugt eine vollständige HTML-Seite als Text. Alle Werte, die vom
Nutzer stammen (Titel, Beschreibung, Eingaben), werden mit ``html.escape`` maskiert,
damit eingegebener HTML-Code nie ausgeführt wird. Die Seiten brauchen kein JavaScript.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from datetime import date
from html import escape
from urllib.parse import urlencode

from todo_manager.model import (
    MAX_DESCRIPTION_LENGTH,
    MAX_TITLE_LENGTH,
    Priority,
    SortKey,
    Status,
    Task,
    TaskInfo,
)

MISSING = "–"
OVERDUE_MARK = "ÜBERFÄLLIG"

# Klassen für die farbigen Kennzeichen in style.css
_PRIORITY_CLASS = {Priority.HIGH: "hoch", Priority.MEDIUM: "mittel", Priority.LOW: "niedrig"}
_STATUS_CLASS = {Status.OPEN: "offen", Status.IN_PROGRESS: "arbeit", Status.DONE: "erledigt"}
_SORT_LABELS = {"": "ID", SortKey.DUE.value: "Frist", SortKey.PRIORITY.value: "Priorität"}


def format_date(value: date | None) -> str:
    """Datum als TT.MM.JJJJ (REQ-11), fehlendes Datum als „–“."""
    return value.strftime("%d.%m.%Y") if value is not None else MISSING


# --- Grundgerüst ----------------------------------------------------------------------


def page(title: str, content: str) -> str:
    """Vollständige HTML-Seite mit Kopfzeile und Stylesheet."""
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · To-do-Manager</title>
<link rel="stylesheet" href="/static/style.css">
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
    role = "alert" if kind == "fehler" else "status"
    return f'<div class="hinweis {kind}" role="{role}">{escape(text)}</div>'


def _options(values: Iterable[tuple[str, str]], selected: str) -> str:
    """``<option>``-Liste; der Eintrag mit dem Wert ``selected`` ist ausgewählt."""
    return "".join(
        f'<option value="{escape(value)}"{" selected" if value == selected else ""}>'
        f"{escape(label)}</option>"
        for value, label in values
    )


def _priority_badge(priority: Priority) -> str:
    return f'<span class="badge prio-{_PRIORITY_CLASS[priority]}">{priority.value}</span>'


def _status_badge(status: Status) -> str:
    return f'<span class="badge status-{_STATUS_CLASS[status]}">{status.value}</span>'


def _due_html(info: TaskInfo) -> str:
    """Frist als TT.MM.JJJJ; überfällige Aufgaben mit Kennzeichen „ÜBERFÄLLIG“ (REQ-18)."""
    text = escape(format_date(info.task.due))
    if info.is_overdue:
        return f'{text} <span class="badge ueberfaellig">{OVERDUE_MARK}</span>'
    return text


# --- Formularfelder (Anlegen und Bearbeiten) --------------------------------------------


def _task_fields(values: Mapping[str, str]) -> str:
    """Eingabefelder für Titel, Beschreibung, Priorität und Frist."""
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
           value="{escape(values.get("frist", ""))}" placeholder="z. B. 31.07.2027">
  </label>
  <label class="feld ganz">Beschreibung
    <textarea name="beschreibung" rows="2" maxlength="{MAX_DESCRIPTION_LENGTH}"
              placeholder="Notizen zur Aufgabe (optional)">{description}</textarea>
  </label>"""


# --- Seiten ------------------------------------------------------------------------------


def list_page(
    items: list[TaskInfo],
    filters: Mapping[str, str],
    form: Mapping[str, str],
    success: str | None = None,
    error: str | None = None,
) -> str:
    """Startseite: neue Aufgabe anlegen, filtern, sortieren, Liste (UC-01, UC-05, UC-07, UC-08).

    Args:
        items: Anzuzeigende Aufgaben, bereits gefiltert und sortiert.
        filters: Aktuelle Filter- und Sortierwerte (``status``, ``prioritaet``, ``sortieren``).
        form: Eingaben im Formular „Neue Aufgabe“, z. B. nach einem Fehler.
        success: Erfolgsmeldung, z. B. „Aufgabe 3 angelegt.“
        error: Fehlermeldung, z. B. zu einem ungültigen Titel.
    """
    status_filter = filters.get("status", "")
    priority_filter = filters.get("prioritaet", "")
    sort = filters.get("sortieren", "")
    has_filter = bool(status_filter or priority_filter)

    new_form = f"""
<section class="karte">
  <h1>Neue Aufgabe</h1>
  {_notice(error, "fehler")}
  <form method="post" action="/aufgaben" class="raster">
    {_task_fields({"prioritaet": Priority.MEDIUM.value, **form})}
    <div class="aktionen ganz"><button class="knopf primaer" type="submit">Anlegen</button></div>
  </form>
</section>"""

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

    count = f'<span class="anzahl">{len(items)}</span>' if items else ""
    tasks = f"""
<section class="karte">
  <h2>Aufgaben {count}</h2>
  {filter_form}
  {listing}
</section>"""
    return page("Aufgaben", _notice(success, "erfolg") + new_form + tasks)


def _list_row(info: TaskInfo, back: Mapping[str, str]) -> str:
    """Eine Tabellenzeile mit Statuswechsel direkt in der Liste (UC-04)."""
    task = info.task
    statuses = _options(((s.value, s.value) for s in Status), task.status.value)
    hidden = "".join(
        f'<input type="hidden" name="zurueck_{escape(k)}" value="{escape(v)}">'
        for k, v in back.items()
    )
    row_class = ' class="erledigt"' if task.status is Status.DONE else ""
    title_link = f'<a href="/aufgaben/{task.id}">{escape(task.title)}</a>'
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
    fields = [
        ("ID", str(task.id)),
        ("Titel", escape(task.title)),
        ("Beschreibung", escape(task.description) if task.description else MISSING),
        ("Priorität", _priority_badge(task.priority)),
        ("Frist", _due_html(info)),
        ("Status", _status_badge(task.status)),
    ]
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
        "frist": task.due.strftime("%d.%m.%Y") if task.due is not None else "",
    }


def delete_page(task: Task) -> str:
    """Rückfrage vor dem Löschen mit Titel der Aufgabe (UC-03, REQ-09)."""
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
    params = {k: v for k, v in filters.items() if v} | message
    return "/" + (f"?{urlencode(params)}" if params else "")
