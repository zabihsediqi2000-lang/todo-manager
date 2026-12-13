// Systembenachrichtigungen für fällige Aufgaben (CR-03, REQ-26, UC-10, ADR-007).
//
// Die Datei ist eine reine Ergänzung: Ohne sie funktioniert die Weboberfläche vollständig.
// Welche Aufgaben fällig sind, entscheidet der Server (/erinnerungen); hier wird nur
// angezeigt und gemerkt, woran heute schon erinnert wurde.
//
// Ablauf: Beim Laden der Seite und danach alle 15 Minuten fragt pruefen() den Server nach
// den fälligen Aufgaben. Für jede Aufgabe, an die heute noch nicht erinnert wurde, zeigt
// der Browser eine Windows-Benachrichtigung. Grenze: Das klappt nur, solange ein Tab mit
// der Seite offen ist (Einschränkung im Testbericht).
//
// Warum JavaScript? Nur der Browser darf Systembenachrichtigungen zeigen; der Python-Server
// kann das nicht (ADR-007). Entstanden am 10.12.2026 (#68, CR-03).
"use strict";

// Alles in einer sofort ausgeführten Funktion, damit keine Namen global sichtbar werden

(() => {
  // Feste Werte: wie oft geprüft wird und unter welchem Namen der Browser sich etwas merkt
  const PRUEF_ABSTAND_MS = 15 * 60 * 1000; // alle 15 Minuten (REQ-26)
  const SPEICHER_PRAEFIX = "todo-manager-erinnert-";

  if (!("Notification" in window)) {
    return; // Browser ohne Benachrichtigungen: der Hinweis auf der Seite genügt (AK-15.5)
  }

  // Die zwei Elemente aus web_views.py: Knopf „aktivieren“ und Zustandstext
  const knopf = document.getElementById("erinnerung-aktivieren");
  const zustand = document.getElementById("erinnerung-zustand");

  // Zeigt entweder den Knopf „Erinnerungen aktivieren“ oder den aktuellen Zustand.
  // Der Browser fragt nur nach einem Klick um Erlaubnis, nie ungefragt beim Laden.
  function zeigeZustand() {
    // Nur die Startseite hat diese Elemente; auf anderen Seiten nichts anzeigen
    if (!knopf || !zustand) {
      return;
    }
    // permission ist „default“ (noch nicht gefragt), „granted“ (erlaubt) oder „denied“
    knopf.hidden = Notification.permission !== "default";
    zustand.hidden = Notification.permission === "default";
    zustand.textContent =
      Notification.permission === "granted"
        ? "🔔 Erinnerungen am Computer sind aktiv, solange diese Seite geöffnet ist."
        : "Erinnerungen am Computer sind im Browser blockiert. " +
          "Du kannst sie in den Website-Einstellungen des Browsers erlauben.";
  }

  // Merkt pro Tag, für welche Aufgaben schon eine Benachrichtigung kam (höchstens einmal, AK-15.4).
  function gemeldeteIds(datum) {
    try {
      return new Set(JSON.parse(localStorage.getItem(SPEICHER_PRAEFIX + datum) || "[]"));
    } catch {
      return new Set();
    }
  }

  function merke(datum, ids) {
    try {
      // Einträge früherer Tage werden nicht mehr gebraucht
      for (const schluessel of Object.keys(localStorage)) {
        if (schluessel.startsWith(SPEICHER_PRAEFIX) && schluessel !== SPEICHER_PRAEFIX + datum) {
          localStorage.removeItem(schluessel);
        }
      }
      localStorage.setItem(SPEICHER_PRAEFIX + datum, JSON.stringify([...ids]));
    } catch {
      // Speicher nicht verfügbar: dann wird höchstens erneut erinnert
    }
  }

  // Holt die fälligen Aufgaben vom Server und meldet die noch nicht gemeldeten.
  async function pruefen() {
    // Ohne Erlaubnis nichts tun
    if (Notification.permission !== "granted") {
      return;
    }
    let daten;
    try {
      // Fällige Aufgaben vom eigenen Server holen (web.py, Route /erinnerungen)
      const antwort = await fetch("/erinnerungen", { cache: "no-store" });
      if (!antwort.ok) {
        return;
      }
      daten = await antwort.json();
    } catch {
      return; // Server beendet: beim nächsten Mal erneut versuchen
    }
    // Für jede fällige Aufgabe, die heute noch nicht gemeldet wurde, eine Meldung zeigen
    const gemeldet = gemeldeteIds(daten.datum);
    for (const aufgabe of daten.faellig) {
      if (gemeldet.has(aufgabe.id)) {
        continue;
      }
      // Titel nur als Text: eine Benachrichtigung führt kein HTML aus
      const meldung = new Notification(`To-do-Manager: ${aufgabe.art}`, {
        body: `${aufgabe.titel} (Frist ${aufgabe.frist})`,
        tag: `todo-${aufgabe.id}`, // gleiche Aufgabe ersetzt ihre alte Meldung statt sie zu doppeln
      });
      // Klick auf die Meldung öffnet direkt die Aufgabe
      meldung.onclick = () => {
        window.focus();
        window.location.href = `/aufgaben/${aufgabe.id}`;
      };
      gemeldet.add(aufgabe.id);
    }
    // Gemeldete Aufgaben für heute merken
    merke(daten.datum, gemeldet);
  }

  // Klick auf „aktivieren“: Browser fragt um Erlaubnis, danach sofort prüfen
  if (knopf) {
    knopf.addEventListener("click", async () => {
      await Notification.requestPermission();
      zeigeZustand();
      pruefen();
    });
  }

  // Start: Zustand anzeigen, sofort einmal prüfen und danach alle 15 Minuten wieder
  zeigeZustand();
  pruefen();
  setInterval(pruefen, PRUEF_ABSTAND_MS);
})();
