"""Systemuhr (Komponente „SystemClock“, Datenzugriff/Infrastruktur).

Erfüllt die Schnittstelle ``IClock`` strukturell und importiert deshalb kein Projektmodul
(Detailentwurf 1.4, ADR-004).
"""

# date = Datum ohne Uhrzeit aus der Standardbibliothek
from datetime import date


class SystemClock:
    """Liefert das aktuelle Datum des Rechners."""

    def today(self) -> date:
        """Gibt das heutige Datum zurück."""
        # Eigene Klasse statt direkt date.today() im Service: So kann ein Test ein festes
        # Datum einsetzen (FixedClock), und „überfällig“ (REQ-20) bleibt jeden Tag gleich.
        return date.today()
