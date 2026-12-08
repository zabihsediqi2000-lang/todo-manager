"""Systemuhr (Komponente „SystemClock“, Datenzugriff/Infrastruktur).

Erfüllt die Schnittstelle ``IClock`` strukturell und importiert deshalb kein Projektmodul
(Detailentwurf 1.4, ADR-004).
"""

from datetime import date


class SystemClock:
    """Liefert das aktuelle Datum des Rechners."""

    def today(self) -> date:
        """Gibt das heutige Datum zurück."""
        return date.today()
