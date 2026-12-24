# Konstantin AI Start

Zweisprachige Django-Webapp für Live-KI-Unterricht mit Paul Konstantin Regler. Die Startseite, Kursseiten und selbst gehosteten Assets funktionieren ohne Frontend-Build. Django verarbeitet Terminanfragen, Schüler- und Lehrer-Logins sowie Kündigungs- und Widerrufserklärungen.

## Lokal starten

Python 3.12+ und [uv](https://docs.astral.sh/uv/) installieren, dann im Projektordner:

```sh
uv sync --locked
uv run python manage.py migrate
uv run python manage.py runserver 127.0.0.1:8766
```

[Deutsche Vorschau](http://127.0.0.1:8766/) · [English preview](http://127.0.0.1:8766/en/) · [Figma-Design](https://www.figma.com/design/dBnFJEQ1xgjyYwMmhvybKX?node-id=5-2)

Bei einem iCloud-Ordner lässt sich die virtuelle Umgebung lokal halten. Vor `uv sync` beispielsweise `UV_PROJECT_ENVIRONMENT="$HOME/.cache/konstantin-ai-start/venv"` und `PYTHONPYCACHEPREFIX="$HOME/.cache/konstantin-ai-start/pycache"` exportieren.

## Bedienung

- Fünf zweisprachige Kurse: KI-gestützte Softwareentwicklung, KI-Game-Development in Unity, KI-Workflows und Prompt Engineering, Kreativarbeit mit KI sowie KI im Büro (für Personen mit vorhandenen Fachkenntnissen). Alle Kurse können über die Terminanfrage gewählt werden.

- Der zweisprachige Karrierewegweiser (`/karrierewege/` und `/en/career-paths/`) zeigt neun Berufsfelder, Übungsprojekte, passende Kurse und ein FAQ für Quereinsteiger.

- Die zweisprachige Zertifikatsseite zeigt die Originalnachweise von Coursera als responsive Galerie. Jede Vorschau führt zum Originalzertifikat; die Verifizierungslinks führen zur offiziellen Kursbestätigung.

- Terminanfragen und Vertragserklärungen sind im Django-Admin sichtbar. Zuerst `uv run python manage.py createsuperuser` ausführen. Zur Vorschau werden keine Bestätigungsmails verschickt. Eine Vertragserklärung hat immer einen Textbeleg zum Herunterladen. Wenn SMTP konfiguriert ist, verschickt Django die Bestätigung nach dem Speichern. Fehlgeschlagene Bestätigungen kannst du mit `uv run python manage.py retry_notice_confirmations` erneut senden. Den Befehl jeweils in einem einzelnen Wartungsjob ausführen.
- Im Admin die Gruppen `student` und `teacher` anlegen und die jeweiligen Nutzer zuordnen. Der Rollenlogin prüft die Gruppe serverseitig. Dashboards kommen in einer späteren Ausbaustufe.
- 4, 8 und 12 Monatsstunden lassen sich anfragen, ebenso Zusatzstunden zu einem bestehenden Abo ab 4 Monatsstunden. Beträge in EUR-Cent und Stundendauer werden erst nach Konfiguration angezeigt. Für 16- und 17-Jährige schließt ein Elternteil oder ein anderer Erziehungsberechtigter kostenpflichtige Verträge.
- Für den Sandbox-Checkout `CHECKOUT_SANDBOX=1`, die vorgesehenen Preisbeträge sowie die Test-Zugangsdaten und Plan-IDs setzen. Die Provider-Preise werden mit der Serverkonfiguration abgeglichen. Der Browserrücksprung stellt keine Zahlungsbestätigung dar und vergibt keine Berechtigung.

Die Variablen in [.env.example](.env.example) werden als Prozessumgebung gelesen. Lokal lassen sie sich mit `uv run --env-file .env …` setzen. Für ein Deployment die Werte aus dem Host oder Secret Store beziehen.

## Vor öffentlichen Buchungen

Produktionsdomain, konkrete Preise und Stundendauer, Anbieter- und Hostdaten, verlässliche SMTP-Zustellung sowie Vertragsbedingungen für Termine, Laufzeiten und Zusatzstunden finalisieren. Prüfen lassen, wie das konkrete Live-Format und die freiwillige DevForge-Nutzung nach FernUSG einzuordnen sind. Öffentliche Texte und Produktiv-Checkout müssen mit dem konkreten Leistungsangebot übereinstimmen.

Der Zahlungsadapter unterstützt die offiziellen Sandbox-Endpunkte. Für Produktivzahlungen sind ein bestätigter Katalog, verifizierte Webhooks, Zuordnung von Vertrag und Zahlung, Storno- und Erstattungsabläufe sowie ein Provider-Test für die vollständige Laufzeit des Abos erforderlich. Vor einem öffentlich erreichbaren Deployment Login und Formulare am Reverse Proxy begrenzen, SMTP überwachen und die Aufbewahrungsfristen in der Betriebsumgebung konfigurieren.

Für die Domain `SITE_URL`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_DEBUG=0` und einen eigenen `DJANGO_SECRET_KEY` setzen. PostgreSQL- und SMTP-Variablen konfigurieren. Statische Assets über `uv run python manage.py collectstatic --noinput` vorbereiten. Für den WSGI-Server steht `uv run gunicorn config.wsgi:application` zur Verfügung. Indexierung lässt sich separat über `SITE_INDEXABLE=1` freigeben.

## Checks

```sh
uv run ruff check
uv run ruff format --check
uv run python manage.py check
uv run python manage.py makemigrations --check
uv run python manage.py test
```

[SEO und GEO](docs/seo-geo.md) · [Redaktion und Bildquellen](docs/editorial.md) · [Design-QA](design-qa.md)
