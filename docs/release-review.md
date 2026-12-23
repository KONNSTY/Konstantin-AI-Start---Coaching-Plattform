# Code- und Release-Review

| Vorher | Nachher | Grund |
| --- | --- | --- |
| Ein Modul verarbeitete alle öffentlichen und privaten Routen | Öffentliche Seiten, Darstellung und Anmelde- oder Formularlogik haben eigene Module | Zuständigkeiten und Tests lassen sich leichter nachvollziehen |
| Lange Footer-Links liefen bei 320 px über | Links können im Footer umbrechen | Kein horizontaler Seiten-Scroll |
| Der Sprachwechsel zeigte einen anderen Text als im zugänglichen Namen | Der zugängliche Name enthält die sichtbare Sprachkennung | Tastatur- und Sprachsteuerung können denselben Link ansprechen |
| Drittanbieter-Checkout konnte im Testmodus Preise aus dem Anbieter-Dashboard übernehmen | EUR-Bruttobetrag und monatlicher Rhythmus werden serverseitig geprüft | Sichtbarer Preis und Provider-Konfiguration müssen übereinstimmen |

## Defensive Prüfung

Geprüft wurden Formularvalidierung und CSRF, Gruppenautorisation, Session- und Cache-Header, sichere Produktionscookies, die privat gebundene Belegabfrage, die Liste erlaubter Zahlungsziele und die serverseitige Sandbox-Konfiguration. Django prüft die Eingaben, Adminzugänge sind von Lehrer- und Schülerrollen getrennt, Belege erfordern dieselbe Browsersitzung. Der Startversuch des verwalteten Codex-Security-Scans endete nach 300 Sekunden im Workbench-Timeout. Der lokale Abhängigkeitsaudit meldete keine bekannten Schwachstellen.

## Vor Produktivbetrieb

Für Produktivbuchungen fehlen freigegebene Preise und Stundendauer, vollständige Anbieter- und Betriebsdaten, ein geprüfter Zahlungslebenszyklus mit Webhooks, Zuordnung, Erstattung und Kündigung beim Zahlungsanbieter sowie der reale E-Mail-Zustelltest. Die Darstellung des Live-Unterrichts und des freiwilligen Lernplaygrounds ist mit dem künftigen Vertrag und dem FernUSG abzugleichen. Die Rechtstexte sind Entwürfe mit den veröffentlichten Anbieterangaben. Die Verbraucherfunktionen für Kündigung und Widerruf folgen den amtlichen Fassungen.

Rechtsquellen: [§ 312k BGB](https://www.gesetze-im-internet.de/bgb/__312k.html) · [§ 356a BGB](https://www.gesetze-im-internet.de/bgb/__356a.html) · [§ 5 DDG](https://www.gesetze-im-internet.de/ddg/__5.html) · [§ 25 TDDDG](https://www.gesetze-im-internet.de/tdddg/__25.html) · [FernUSG](https://www.gesetze-im-internet.de/fernusg/BJNR025250976.html)
