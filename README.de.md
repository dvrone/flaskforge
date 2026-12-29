<p align="center">
  <img src="https://raw.githubusercontent.com/dvrone/flaskforge/main/logo.png" alt="flaskforge logo" width="400">
</p>

<p align="center"><b>Eine Django-ähnliche CLI für Flask.</b></p>

<p align="center">
  <a href="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml"><img src="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://pypi.org/project/flaskforge-cli/"><img src="https://img.shields.io/pypi/v/flaskforge-cli" alt="PyPI version"></a>
</p>

<p align="center"><a href="https://github.com/dvrone/flaskforge/blob/main/README.md">English</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.zh.md">简体中文</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.ja.md">日本語</a> | <b>Deutsch</b> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.ru.md">Русский</a></p>

flaskforge erzeugt das Gerüst für ein großes, gut strukturiertes Flask-Projekt
(App-Factory, Einstellungen je Umgebung, `INSTALLED_APPS` wie in Django, Tests, Docker)
und bindet Flask-Erweiterungen mit einem einzigen Befehl ein.

```bash
pipx install flaskforge-cli          # oder: pip install flaskforge-cli
flaskforge startproject shop --preset web
cd shop
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py makemigrations -m "initial" && python manage.py migrate
python manage.py createsuperuser
python manage.py runserver           # http://127.0.0.1:8000
```

Das PyPI-Paket heißt **`flaskforge-cli`**; der Befehl und das Python-Paket heißen `flaskforge`.
Erfordert Python 3.9 oder neuer.

Mit `flaskforge --version` lässt sich prüfen, welche CLI-Version installiert ist.

## Befehle

### Global: `flaskforge ...`

| Befehl | Funktion |
| --- | --- |
| `startproject NAME [DIR] [--preset P] [-e EXT,...] [--install] [--force] [--dry-run]` | Legt ein Projekt an. Presets: `minimal` (Standard), `web`, `api`, `full`. Mit `-e` oder `--with` werden dem gewählten Preset Erweiterungen hinzugefügt. |
| `startapp NAME [--api] [--force]` | Legt eine App unter `apps/` an und registriert sie in `INSTALLED_APPS`. `--force` kann generierte Dateien außerhalb des neuen App-Verzeichnisses überschreiben, etwa `tests/test_NAME.py`, aber kein vorhandenes App-Verzeichnis ersetzen. |
| `add EXT... [--no-install] [--force]` | Installiert Erweiterungen mit `pip install` und bindet sie in das Projekt ein. Mehrere Namen werden durch Leerzeichen getrennt, z. B. `flaskforge add sqlalchemy login`. |
| `extensions` | Listet die unterstützten Erweiterungen und Presets auf. Ein Häkchen bedeutet, dass die Erweiterung im aktuellen Projekt konfiguriert ist, nicht dass ihre Python-Pakete installiert sind. |

`startapp`, `add` und `extensions` funktionieren aus jedem Unterverzeichnis eines Projekts.

`flaskforge startproject --install` installiert die Pakete aus der generierten `requirements-dev.txt` in die Python-Umgebung, in der FlaskForge läuft. Wenn du FlaskForge mit pipx installiert hast, folge der Anleitung oben, um die Abhängigkeiten in der virtuellen Umgebung deines Projekts zu installieren.

`flaskforge add --no-install` überspringt `pip install`, konfiguriert die Erweiterungen aber trotzdem und aktualisiert die Requirements-Dateien des Projekts. Es ist kein Probelauf (Dry Run).

### Presets

| Preset | Enthaltene Erweiterungen |
| --- | --- |
| `minimal` | keine |
| `web` | `sqlalchemy`, `migrate`, `login`, `wtf` |
| `api` | `sqlalchemy`, `migrate`, `marshmallow`, `cors`, `jwt`, `limiter` |
| `full` | `sqlalchemy`, `migrate`, `login`, `wtf`, `mail`, `cors`, `jwt`, `cache`, `limiter`, `babel`, `marshmallow`, `admin`, `compress`, `debugtoolbar` |

Mit `-e`/`--with` werden einem Preset Erweiterungen hinzugefügt, entweder als `-e socketio,talisman` oder als `-e socketio -e talisman`. `socketio` und `talisman` sind in keinem Preset enthalten und werden daher mit `-e` oder `flaskforge add` hinzugefügt.

### Auf Projektebene: `python manage.py ...`

Neben den folgenden Befehlen funktionieren hier auch `startapp`, `add` und `extensions`. Zum Anlegen eines Projekts dient `flaskforge startproject`.

| Befehl | Funktion |
| --- | --- |
| `runserver [-h HOST] [-p PORT] [--debug/--no-debug] [--reload/--no-reload]` | Startet den Entwicklungsserver (lauscht standardmäßig auf `127.0.0.1:8000`). Der Debug-Modus richtet sich standardmäßig nach der App-Konfiguration, das automatische Neuladen nach der daraus resultierenden Debug-Einstellung. |
| `makemigrations [-m MSG]` | Erstellt Migrationen. `init` wird nur dann vorher ausgeführt, wenn das Verzeichnis `migrations/` nicht existiert. |
| `migrate [--revision REV]` | Wendet Migrationen bis `REV` an (Standard: `head`) |
| `rollback [--revision REV]` | Setzt Migrationen bis `REV` zurück (Standard: `-1`, eine Revision zurück) |
| `createsuperuser` | Legt einen Admin-Benutzer an (wenn `login` installiert ist) |
| `test [LABEL...] [pytest args]` | Führt die Tests mit `APP_ENV=testing` aus (siehe unten) |
| `check` | Lädt die App und zählt Blueprints und Routen, ohne den eingebauten Endpunkt `static`. Einzelne Routen zeigt `routes` an. |
| `shell`, `routes`, `run` | Eingebaute Flask-Befehle |

`makemigrations`, `migrate` und `rollback` benötigen die Erweiterung `migrate`. In einem Standardprojekt mit dem Preset `minimal` wird sie mit `python manage.py add migrate` hinzugefügt.

#### Tests ausführen

`manage.py test` benötigt pytest. Falls es fehlt, führe in der Umgebung des Projekts `python -m pip install -r requirements-dev.txt` aus.

```bash
python manage.py test                       # alle Tests
python manage.py test products              # tests/test_products.py (Name einer App oder eines Themas)
python manage.py test products accounts     # mehrere Labels
python manage.py test products -x -k create # alles nach den Labels geht an pytest
python manage.py test tests/test_main.py::test_health   # Pfade und Node-IDs funktionieren auch
```

Relative Testpfade werden ausgehend von dem Verzeichnis aufgelöst, das `manage.py` enthält.
Labels stehen an erster Stelle. Ein Label `x` übergibt alle passenden Pfade an pytest: `tests/test_x.py`, `tests/x/`, `apps/x/tests/` und `apps/x/tests.py`. Ein unbekanntes Label wird als Fehler gemeldet, statt stillschweigend nichts auszuführen.
Tests laufen immer mit `APP_ENV=testing` (SQLite im Arbeitsspeicher, CSRF und Rate-Limits deaktiviert), unabhängig davon, was in deiner Shell oder `.env` steht. So wird die Entwicklungsdatenbank nie angerührt. Der Exit-Code ist der von pytest, wodurch sich der Befehl gut für CI eignet.

### In einem vorhandenen Verzeichnis initialisieren (z. B. in einem frischen Git-Klon)

```bash
git clone git@github.com:you/flask-notes-app.git && cd flask-notes-app
flaskforge startproject flask_notes . --preset web --dry-run  # erst eine Vorschau
flaskforge startproject flask_notes . --preset web            # dann anwenden
```

Hat der aktuelle Ordner bereits einen gültigen Projektnamen, verwendet `flaskforge startproject .` diesen Namen und erzeugt das Gerüst direkt dort. Projektnamen müssen mit einem ASCII-Buchstaben beginnen und dürfen nur ASCII-Buchstaben, Ziffern, Bindestriche und Unterstriche enthalten.

`startproject` funktioniert auch in einem nicht leeren Verzeichnis. Standardmäßig werden vorhandene Dateien nicht überschrieben:

| Vorhandene Datei | Was passiert |
| --- | --- |
| `README.md`, `AGENTS.md` | bleibt unverändert |
| `.gitignore` | fehlende Einträge werden angehängt, deine Zeilen bleiben vorne |
| `.env`, `.env.example` | fehlende `KEY=value`-Paare werden angehängt, deine Werte bleiben |
| `.git/`, `LICENSE`, jede Datei, die flaskforge nicht generiert | bleibt unberührt |
| jede andere Datei, die flaskforge generiert (`manage.py`, `config/settings.py`, ...) | **Konflikt** |

Alle Konflikte werden erkannt, bevor etwas geschrieben wird. Gibt es welche, listet der Befehl sie auf und bricht ab, ohne eine einzige Datei zu ändern. Verschiebe die Dateien oder übergib `--force`, um sie zu überschreiben (`README.md`, `AGENTS.md`, `.gitignore` und `.env`-Dateien bleiben trotzdem erhalten, und Verzeichnisse werden nie ersetzt). Mit `--dry-run` lässt sich das Ergebnis ansehen, ohne etwas zu schreiben. Die Vorschau kann auch dann erfolgreich enden, wenn sie Konflikte meldet; prüfe daher die Ausgabe, bevor du die Änderungen anwendest.
Auch zusammen mit `--install` installiert `--dry-run` keine Abhängigkeiten.

## Generierte Struktur

```
config/settings.py   Konfigurationen Base / Development / Testing / Production, INSTALLED_APPS
core/__init__.py     Factory create_app(); lädt jede App aus INSTALLED_APPS
core/extensions.py   Instanzen der Erweiterungen (db, login_manager, ...), von `add` befüllt
apps/<name>/         views.py (bp), models.py; Tests in tests/
templates/ static/   gemeinsame Templates (base.html) und Assets
tests/               pytest, mit den Fixtures app/client
wsgi.py Dockerfile .env AGENTS.md
```

`AGENTS.md` erklärt KI-Coding-Agenten (Claude Code, Codex, Cursor, ...), wie das Projekt funktioniert: Befehle von `manage.py` nutzen statt von Hand zu verdrahten, die `# forge:`-Marker behalten, `manage.py test` ausführen und die sicheren Standardeinstellungen beibehalten. flaskforge selbst ist für LLMs in [`llms.txt`](https://raw.githubusercontent.com/dvrone/flaskforge/main/llms.txt) beschrieben.

Verwende App-Namen in kleingeschriebenem snake_case wie `user_profiles`; Bindestriche sind nicht erlaubt.

`startapp products` erzeugt eine HTML-Seite unter `/products/` und ein Template in `apps/products/templates/products/`. Mit `startapp products --api` liefert die Start-Route JSON unter `/api/products/`, und es wird kein HTML-Template generiert.

Jede App in `INSTALLED_APPS` wird automatisch geladen:

| Datei | Zweck |
| --- | --- |
| `models.py` | Wird importiert, damit ORM und Migrationen deine Modelle sehen |
| `events.py` | Wird importiert (z. B. Handler für Flask-SocketIO) |
| `admin.py` | Wird importiert (Model-Views für Flask-Admin, wie Djangos `admin.py`) |
| `views.py` | Definiere `bp` oder eine nicht leere Liste `blueprints`. Sind beide definiert, hat eine nicht leere Liste Vorrang. |
| `commands.py` | `commands = [...]` werden der CLI hinzugefügt |

Apps werden im Plural benannt, Klassen im Singular: `startapp products` erzeugt `apps/products/` (URL `/products/`, Templates in `products/`) mit `Product`, `ProductForm` und `ProductSchema`. Nur das letzte Wort eines snake_case-Namens wird in den Singular gesetzt (`blog_categories` -> `BlogCategory`); unregelmäßige Plurale (`people` -> `Person`) und unzählbare Wörter (`news` -> `News`) werden berücksichtigt.

Unter `/api` eingehängte Blueprints sind vom CSRF-Schutz ausgenommen (JSON-APIs mit Token-Authentifizierung).

## Unterstützte Erweiterungen

| Schlüssel | Paket | Hinweise |
| --- | --- | --- |
| `sqlalchemy` | Flask-SQLAlchemy | `db`, `TimestampMixin` in `core/mixins.py` |
| `migrate` | Flask-Migrate | Benötigt `sqlalchemy` |
| `login` | Flask-Login | Erzeugt `apps/accounts` (User, Registrierung, Login, Logout, `createsuperuser`) |
| `admin` | Flask-Admin | Oberfläche unter `/admin`, **nur für Benutzer mit `is_admin`**; benötigt `login` |
| `wtf` | Flask-WTF | Formulare und globaler CSRF-Schutz |
| `mail` | Flask-Mail | |
| `cors` | Flask-CORS | Gilt für `/api/*` |
| `jwt` | Flask-JWT-Extended | |
| `cache` | Flask-Caching | |
| `limiter` | Flask-Limiter | |
| `babel` | Flask-Babel | |
| `marshmallow` | Flask-Marshmallow | Benötigt `sqlalchemy` |
| `socketio` | Flask-SocketIO | `runserver` verwendet automatisch `socketio.run()`. Standardmäßig sind nur Verbindungen vom selben Origin erlaubt; für ein Frontend auf einem anderen Origin setze `SOCKETIO_CORS_ORIGINS` (durch Kommas getrennt) in `.env`. Handler gehören in `apps/<name>/events.py` |
| `debugtoolbar` | Flask-DebugToolbar | Entwicklungsabhängigkeit, nur bei `DEBUG=True` aktiv |
| `talisman` | Flask-Talisman | HTTPS in Produktion erzwungen |
| `compress` | Flask-Compress | |

Abhängigkeiten werden automatisch aufgelöst (`add admin` fügt auch `login` und `sqlalchemy` hinzu).
Eine neue Erweiterung wird ergänzt, indem man einen `Extension(...)`-Eintrag an `src/flaskforge/registry.py` anhängt.

### Admin-Oberfläche

Erstelle in einem neuen Projekt zuerst die initiale Datenbankmigration und wende sie an, bevor du einen Admin anlegst:

```bash
python manage.py add admin migrate
python manage.py makemigrations -m "accounts"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
# unter /accounts/login anmelden, dann /admin/ öffnen
```

Wurde die Migration für accounts bereits angewendet, überspringe `makemigrations` und `migrate`.

Registriere die Modelle deiner eigenen Apps in `apps/<name>/admin.py` (wird von `startapp` automatisch erzeugt, wenn `admin` installiert ist). Verwende immer `SecureModelView` aus `core/admin_views.py`: Eine einfache Flask-Admin-View hat keine Zugriffskontrolle. Anonyme Besucher werden zur Login-Seite weitergeleitet, angemeldete Benutzer ohne Admin-Rechte erhalten `403`.

Ist Flask-Babel in deiner Umgebung installiert, führe auch `add babel` aus: Flask-Admin verwendet es automatisch, und es muss initialisiert werden.

## Funktionsweise

`add` fügt Code oberhalb der Markierungskommentare `# forge:...` in `core/extensions.py` und `config/settings.py` ein. Bitte behalte diese Kommentare bei. Die Operationen sind idempotent (denselben Befehl zweimal auszuführen ändert nichts), und vorhandene Dateien werden ohne `--force` nie überschrieben.
Die Projektmetadaten liegen in `.flaskforge.json`. Dort bereits erfasste Erweiterungen werden von `add --force` weder neu installiert noch neu konfiguriert.

## Entwicklung

```bash
git clone https://github.com/dvrone/flaskforge.git && cd flaskforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Die CI führt die Testsuite mit Python 3.9-3.13 aus, baut und installiert das Paket in einer sauberen Umgebung und erzeugt ein Projekt mit dem Preset `full` samt eigener Tests. Der Workflow läuft bei Pushes auf `main` und bei Pull Requests.

### Veröffentlichen

```bash
# Version in pyproject.toml und src/flaskforge/__init__.py erhöhen, dann:
rm -rf dist && python -m build && twine upload dist/*
git commit -am "Release X.Y.Z" && git tag vX.Y.Z && git push origin main --tags
```

## Lizenz

Siehe [LICENSE](https://github.com/dvrone/flaskforge/blob/main/LICENSE).
