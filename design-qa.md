# Design-QA

final result: passed

## Vergleich

Die finale Figma-Fassung enthält [Desktop-Startseite](https://www.figma.com/design/dBnFJEQ1xgjyYwMmhvybKX?node-id=4-2), [mobile Startseite](https://www.figma.com/design/dBnFJEQ1xgjyYwMmhvybKX?node-id=4-434) und [Terminformular](https://www.figma.com/design/dBnFJEQ1xgjyYwMmhvybKX?node-id=4-856). Verwendet wurden browsergerenderte Ansichten des Django-Frontends, ohne Anmeldung, mit deutschen Texten und ohne laufende Animation für den Startseitenvergleich.

| Ansicht | Figma-Bild | Browser-Bild | CSS-Viewport und Dichte |
| --- | --- | --- | --- |
| Startseite Desktop | `figma-desktop.png`, 1440 × 5744 | `home-1440.png`, 1440 × 5743 | 1440 × 1000, DPR 1 |
| Startseite mobil | `figma-mobile.png`, 390 × 7721 | `home-390.png`, 390 × 7721 | 390 × 844, DPR 1 |
| Terminformular | `figma-booking.png`, 1440 × 1491 | `booking-1440.png`, 1440 × 1000 | 1440 × 1000, DPR 1, gleicher oberer Ausschnitt |

Artefakte liegen im Visualisierungsordner dieses Codex-Threads unter `2026/12/23/01a2a3b1-665b-7c62-bd2f-1b744ec5cab9`. Die Dateien `compare-home-1440.png`, `compare-home-390.png`, `compare-hero-1440.png`, `compare-hero-390.png` und `compare-booking-1440.png` zeigen jeweils Figma links und den Browser rechts. Die jeweiligen Vergleichspaare wurden gleich skaliert. Für das Terminformular wurden 1000 CSS-Pixel von oben verglichen.

## Ergebnisse

- **Typografie und Text:** Überschriften und Umbrüche im Einstieg und Terminformular stimmen überein. Outfit ist im Browser geladen. Agrave Pro ist lokal als Webfont eingebunden. In Figma wurde die handschriftliche Bildunterschrift als Grafik übernommen, damit der Import sie mit der richtigen Schrift zeigt.
- **Raster und Abstände:** Die Abschnittsfolge und die Positionen von Kurskarten, Berufsabschnitt, Formular und Abschluss-CTA stimmen in den verglichenen Ansichten überein. Die minimale Abweichung von einem Pixel in der Höhe des Desktop-Exports ist eine Rundungsdifferenz.
- **Farben und Bedienelemente:** Navy, Warmweiß, Grün und Lavendel sind konsistent. Linien an nativen Formularfeldern und Details werden im Figma-Export stellenweise anders gerastert. Der Browser ist für native Interaktionen maßgeblich.
- **Bilder:** Die drei Kursillustrationen und das neue Titelbild sind vollständig sichtbar. Desktop und Mobilansicht verwenden unterschiedliche Auflösungen. Alle Bilder wurden vor den Vergleichsaufnahmen geladen. Die etwas andere Schärfe im mobilen Figma-Bild entsteht durch dessen größere Bildvariante.
- **Inhalt:** Erwachsenenfokus, „KI verändert, wie wir arbeiten“, Beispiele für Softwareentwicklung und Marketing sowie die Buchung für Jugendliche ab 16 sind in der finalen Fassung enthalten.

## Iterationen und Funktionstests

Der erste Browserlauf zeigte einen um 19 px überstehenden Footer-Link bei 320 px. Die maximale Linkbreite und der Textumbruch beheben das. axe markierte den Sprachwechsel, weil der Name die sichtbare Kennzeichnung nicht enthielt. Der Name wurde ergänzt. Im ersten Figma-Vergleich verwendete die Akzentschrift einen Ersatzfont und das Handy-Akkordeon war geschlossen. Die typografische Umsetzung, das Buchungs-Heading und die Akkordeon-Gruppen wurden für die neuen Frames angepasst. Die anschließenden Vergleichsbilder zeigen die überarbeitete Erwachsenenfassung.

Chrome und Playwright wurden bei 320, 390, 768, 1024 und 1440 CSS-Pixeln geprüft. Getestet wurden Tastaturbedienung des Menüs, Sprachwechsel, FAQ, Kursauswahl, Vorauswahl im Formular, Absenden einer Terminanfrage, Widerrufsformular und Download des Belegs. GSAP und ScrollTrigger liefen bei normaler Bewegungseinstellung. Die verglichenen Screenshots wurden statisch aufgenommen. Keine JavaScript-Seitenfehler oder fehlgeschlagenen lokalen Anfragen im Browserlauf. axe meldete auf der Desktop- und Mobilstartseite und im Terminformular keine Verstöße für die geprüften WCAG-A/AA-Regeln.

Weitere Browser, echte Provider-Zahlungen und die SMTP-Zustellung waren nicht Teil dieses lokalen Browserlaufs.

## Aktualisierung: KI für die Karriere und Profil

Die [aktualisierte Figma-Startseite](https://www.figma.com/design/dBnFJEQ1xgjyYwMmhvybKX?node-id=5-2) stellt die berufliche Vorbereitung an den Anfang. Die [Mobilansicht](https://www.figma.com/design/dBnFJEQ1xgjyYwMmhvybKX?node-id=5-444) und das [Terminformular](https://www.figma.com/design/dBnFJEQ1xgjyYwMmhvybKX?node-id=5-888) wurden ebenfalls neu importiert.

In Chrome wurden Startseite, Abschnittsfolge, vollständiger Profilname, geladene Porträtdatei und horizontale Breite bei 320, 390, 768 und 1440 CSS-Pixeln auf Deutsch und Englisch geprüft. Die deutsche Startseite war im axe-Test bei 390 und 1440 CSS-Pixeln frei von Verstößen für die geprüften WCAG-A/AA-Regeln. Die Browseraufnahmen `start-390.png`, `start-1440.png`, `profil-390.png` und `profil-1440.png` liegen im Unterordner `career-profile` der Visualisierungsartefakte.
