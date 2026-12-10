// Systembenachrichtigungen für fällige Aufgaben (CR-03, REQ-26, UC-10, ADR-007).
//
// Die Datei ist eine reine Ergänzung: Ohne sie funktioniert die Weboberfläche vollständig.
// Welche Aufgaben fällig sind, entscheidet der Server (/erinnerungen); hier wird nur
// angezeigt und gemerkt, woran heute schon erinnert wurde.
"use strict";

(() => {
  const PRUEF_ABSTAND_MS = 15 * 60 * 1000; // alle 15 Minuten (REQ-26)
  const SPEICHER_PRAEFIX = "todo-manager-erinnert-";

  if (!("Notification" in window)) {
    return; // Browser ohne Benachrichtigungen: der Hinweis auf der Seite genügt (AK-15.5)
  }

  const knopf = document.getElementById("erinnerung-aktivieren");
  const zustand = document.getElementById("erinnerung-zustand");

  function zeigeZustand() {
    if (!knopf || !zustand) {
      return;
    }
    knopf.hidden = Notification.permission !== "default";
    zustand.hidden = Notification.permission === "default";
    zustand.textContent =
      Notification.permission === "granted"
        ? "🔔 Erinnerungen am Computer sind aktiv, solange diese Seite geöffnet ist."
        : "Erinnerungen am Computer sind im Browser blockiert. " +
          "Du kannst sie in den Website-Einstellungen des Browsers erlauben.";
  }

  // Merkt pro Tag, für welche Aufgaben schon eine Benachrichtigung kam (höchstens einmal).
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

  async function pruefen() {
    if (Notification.permission !== "granted") {
      return;
    }
    let daten;
    try {
      const antwort = await fetch("/erinnerungen", { cache: "no-store" });
      if (!antwort.ok) {
        return;
      }
      daten = await antwort.json();
    } catch {
      return; // Server beendet: beim nächsten Mal erneut versuchen
    }
    const gemeldet = gemeldeteIds(daten.datum);
    for (const aufgabe of daten.faellig) {
      if (gemeldet.has(aufgabe.id)) {
        continue;
      }
      // Titel nur als Text: eine Benachrichtigung führt kein HTML aus
      const meldung = new Notification(`To-do-Manager: ${aufgabe.art}`, {
        body: `${aufgabe.titel} (Frist ${aufgabe.frist})`,
        tag: `todo-${aufgabe.id}`,
      });
      meldung.onclick = () => {
        window.focus();
        window.location.href = `/aufgaben/${aufgabe.id}`;
      };
      gemeldet.add(aufgabe.id);
    }
    merke(daten.datum, gemeldet);
  }

  if (knopf) {
    knopf.addEventListener("click", async () => {
      await Notification.requestPermission();
      zeigeZustand();
      pruefen();
    });
  }

  zeigeZustand();
  pruefen();
  setInterval(pruefen, PRUEF_ABSTAND_MS);
})();
