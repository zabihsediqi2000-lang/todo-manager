"""To-do-Manager: Aufgaben mit Prioritäten, Fristen und Status organisieren.

Wegweiser durch den Code (Schichtenarchitektur, ADR-001; Überblick in
``docs/architecture/03-komponenten-und-schnittstellen.md``):

Präsentation (nimmt Eingaben an, zeigt Ergebnisse):
    ``cli.py``        Kommandozeile ``todo`` (ADR-003)
    ``web.py``        Weboberfläche ``todo-web``: Anfragen annehmen (CR-02, ADR-006)
    ``web_views.py``  Weboberfläche: HTML-Seiten erzeugen
    ``static/``       Gestaltung (``style.css``) und Systembenachrichtigung (``erinnerung.js``)

Geschäftslogik (kennt die Regeln, weiß nichts von Datei oder Bildschirm):
    ``service.py``    ``TaskService``: ein Aufruf je Anwendungsfall (UC-01 bis UC-10)
    ``model.py``      Domänenmodell: ``Task``, ``TaskCollection``, Prüfregeln, Fehlerklassen

Datenzugriff und Infrastruktur (spricht mit der Außenwelt):
    ``repository.py`` Speichern in einer JSON-Datei (ADR-002)
    ``clock.py``      heutiges Datum
    ``mail.py``       E-Mail-Versand (CR-04, ADR-008)

Start (Composition Root, hier werden die Teile zusammengesteckt):
    ``__main__.py``   für ``todo``
    ``web_main.py``   für ``todo-web``

Die Pfeile zeigen nur nach unten: Präsentation → Geschäftslogik → Modell. Datenzugriff
wird über Schnittstellen (``ITaskRepository``, ``IClock``, ``IMailer``) eingesteckt
(ADR-004), damit die Geschäftslogik ohne Datei, Uhr und Mailserver testbar ist.
"""
