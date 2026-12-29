<p align="center">
  <img src="https://raw.githubusercontent.com/dvrone/flaskforge/main/logo.png" alt="flaskforge logo" width="400">
</p>

<p align="center"><b>A Django-like CLI for Flask.</b></p>

<p align="center">
  <a href="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml"><img src="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://pypi.org/project/flaskforge-cli/"><img src="https://img.shields.io/pypi/v/flaskforge-cli" alt="PyPI version"></a>
</p>

<p align="center"><b>English</b> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.zh.md">简体中文</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.ja.md">日本語</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.de.md">Deutsch</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.ru.md">Русский</a></p>

flaskforge scaffolds a large, well-structured Flask project
(app factory, settings per environment, Django-style `INSTALLED_APPS`, tests, Docker)
and wires up Flask extensions with a single command.

```bash
pipx install flaskforge-cli          # or: pip install flaskforge-cli
flaskforge startproject shop --preset web
cd shop
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py makemigrations -m "initial" && python manage.py migrate
python manage.py createsuperuser
python manage.py runserver           # http://127.0.0.1:8000
```

The PyPI package is called **`flaskforge-cli`**; the command and the Python package are `flaskforge`.
Requires Python 3.9+.

Run `flaskforge --version` to check which CLI version is installed.

## Commands

### Global: `flaskforge ...`

| Command | What it does |
| --- | --- |
| `startproject NAME [DIR] [--preset P] [-e EXT,...] [--install] [--force] [--dry-run]` | Create a project. Presets: `minimal` (default), `web`, `api`, `full`. Use `-e` or `--with` to add extensions to the chosen preset. |
| `startapp NAME [--api] [--force]` | Create an app under `apps/` and register it in `INSTALLED_APPS`. `--force` can overwrite generated files outside the new app directory, such as `tests/test_NAME.py`, but cannot replace an existing app directory. |
| `add EXT... [--no-install] [--force]` | `pip install` extensions and wire them into the project. Separate names with spaces, e.g. `flaskforge add sqlalchemy login`. |
| `extensions` | List supported extensions and presets. A checkmark means the extension is configured in the current project, not that its Python packages are installed. |

`startapp`, `add` and `extensions` work from any subdirectory of a project.

`flaskforge startproject --install` installs from the generated `requirements-dev.txt` into the Python environment that runs FlaskForge. If you installed FlaskForge with pipx, use the setup above to install dependencies in your project's virtual environment instead.

`flaskforge add --no-install` skips `pip install` but still configures the extensions
and updates the project's requirements files. It is not a dry run.

### Presets

| Preset | Extensions included |
| --- | --- |
| `minimal` | none |
| `web` | `sqlalchemy`, `migrate`, `login`, `wtf` |
| `api` | `sqlalchemy`, `migrate`, `marshmallow`, `cors`, `jwt`, `limiter` |
| `full` | `sqlalchemy`, `migrate`, `login`, `wtf`, `mail`, `cors`, `jwt`, `cache`, `limiter`, `babel`, `marshmallow`, `admin`, `compress`, `debugtoolbar` |

Use `-e`/`--with` to add extensions to a preset, either as `-e socketio,talisman` or as `-e socketio -e talisman`. `socketio` and `talisman` are not in any preset, so add them with `-e` or `flaskforge add`.

### Project-level: `python manage.py ...`

`startapp`, `add`, and `extensions` also work here, along with the commands below. Use `flaskforge startproject` to create a project.

| Command | What it does |
| --- | --- |
| `runserver [-h HOST] [-p PORT] [--debug/--no-debug] [--reload/--no-reload]` | Start the dev server (listens on `127.0.0.1:8000` by default). Debug mode defaults to the app configuration; autoreload defaults to the resulting debug setting. |
| `makemigrations [-m MSG]` | Create migrations. Runs `init` before generating a migration only if the `migrations/` directory does not exist. |
| `migrate [--revision REV]` | Apply migrations up to `REV` (default: `head`) |
| `rollback [--revision REV]` | Revert migrations to `REV` (default: `-1`, one revision back) |
| `createsuperuser` | Create an admin user (when `login` is installed) |
| `test [LABEL...] [pytest args]` | Run the tests with `APP_ENV=testing` (see below) |
| `check` | Load the app and count blueprints and routes, excluding the built-in `static` endpoint. Use `routes` to list individual routes. |
| `shell`, `routes`, `run` | Built-in Flask commands |

`makemigrations`, `migrate`, and `rollback` require the `migrate` extension. For a default `minimal` project, add it with `python manage.py add migrate`.

#### Running tests

`manage.py test` requires pytest. If it is missing, run `python -m pip install -r requirements-dev.txt` in the project's environment.

```bash
python manage.py test                       # whole suite
python manage.py test products              # tests/test_products.py (an app or topic name)
python manage.py test products accounts     # several labels
python manage.py test products -x -k create # anything after the labels goes to pytest
python manage.py test tests/test_main.py::test_health   # paths and node ids work too
```

Relative test paths are resolved from the directory containing `manage.py`.
Labels come first. A label `x` passes all matching paths to pytest: `tests/test_x.py`, `tests/x/`,
`apps/x/tests/` and `apps/x/tests.py`. An unknown label is reported as an error instead of silently running nothing.
Tests always run with `APP_ENV=testing` (in-memory SQLite, CSRF and rate limits off), whatever your
shell or `.env` says, so they never touch your development database. The exit code is pytest's,
which makes the command CI-friendly.

### Initialising inside an existing directory (e.g. a fresh git clone)

```bash
git clone git@github.com:you/flask-notes-app.git && cd flask-notes-app
flaskforge startproject flask_notes . --preset web --dry-run  # preview first
flaskforge startproject flask_notes . --preset web            # apply when ready
```

If the current folder already has a valid project name, `flaskforge startproject .` uses that name and scaffolds in place. Project names must start with an ASCII letter and may contain only ASCII letters, digits, hyphens, and underscores.

`startproject` works in a non-empty directory. By default, it does not overwrite existing files:

| Existing file | What happens |
| --- | --- |
| `README.md`, `AGENTS.md` | kept exactly as is |
| `.gitignore` | missing entries are appended, your lines stay first |
| `.env`, `.env.example` | missing `KEY=value` pairs are appended, your values stay |
| `.git/`, `LICENSE`, any file flaskforge does not generate | untouched |
| any other file flaskforge generates (`manage.py`, `config/settings.py`, ...) | **conflict** |

All conflicts are detected before anything is written. If there are any, the command lists them
and exits without changing a single file. Move the files away, or pass `--force` to overwrite
them (`README.md`, `AGENTS.md`, `.gitignore` and `.env` files are still preserved, and directories are never
replaced). Use `--dry-run` to preview the result without writing anything. The preview can exit successfully even when it reports conflicts, so check its output before applying.
Even with `--install`, `--dry-run` does not install dependencies.

## Generated layout

```
config/settings.py   Base / Development / Testing / Production configs, INSTALLED_APPS
core/__init__.py     create_app() factory; loads every app in INSTALLED_APPS
core/extensions.py   extension instances (db, login_manager, ...), filled in by `add`
apps/<name>/         views.py (bp), models.py; tests in tests/
templates/ static/   shared templates (base.html) and assets
tests/               pytest, with app/client fixtures
wsgi.py Dockerfile .env AGENTS.md
```

`AGENTS.md` tells AI coding agents (Claude Code, Codex, Cursor, ...) how the project works: use `manage.py`
commands instead of hand-wiring, keep the `# forge:` markers, run `manage.py test`, and keep the security
defaults. flaskforge itself is described for LLMs in [`llms.txt`](https://raw.githubusercontent.com/dvrone/flaskforge/main/llms.txt).

Use lowercase snake_case app names such as `user_profiles`; hyphens are not allowed.

`startapp products` creates an HTML page at `/products/` and a template in
`apps/products/templates/products/`. With `startapp products --api`, the starter
route returns JSON at `/api/products/` and no HTML template is generated.

Each app in `INSTALLED_APPS` is auto-loaded:

| File | Purpose |
| --- | --- |
| `models.py` | Imported so the ORM and migrations see your models |
| `events.py` | Imported (e.g. Flask-SocketIO handlers) |
| `admin.py` | Imported (Flask-Admin model views, like Django's `admin.py`) |
| `views.py` | Define `bp` or a non-empty `blueprints` list. If both are defined, a non-empty list takes precedence. |
| `commands.py` | `commands = [...]` are added to the CLI |

Apps are named in the plural and classes in the singular: `startapp products` creates
`apps/products/` (URL `/products/`, templates in `products/`) with `Product`, `ProductForm` and
`ProductSchema`. Only the last word of a snake_case name is singularized (`blog_categories` ->
`BlogCategory`); irregular plurals (`people` -> `Person`) and uncountable words (`news` -> `News`)
are handled.

Blueprints mounted under `/api` are exempt from CSRF (token-authenticated JSON APIs).

## Supported extensions

| Key | Package | Notes |
| --- | --- | --- |
| `sqlalchemy` | Flask-SQLAlchemy | `db`, `TimestampMixin` in `core/mixins.py` |
| `migrate` | Flask-Migrate | Requires `sqlalchemy` |
| `login` | Flask-Login | Scaffolds `apps/accounts` (User, register, login, logout, `createsuperuser`) |
| `admin` | Flask-Admin | Panel at `/admin`, **restricted to `is_admin` users**; requires `login` |
| `wtf` | Flask-WTF | Forms and global CSRF protection |
| `mail` | Flask-Mail | |
| `cors` | Flask-CORS | Applied to `/api/*` |
| `jwt` | Flask-JWT-Extended | |
| `cache` | Flask-Caching | |
| `limiter` | Flask-Limiter | |
| `babel` | Flask-Babel | |
| `marshmallow` | Flask-Marshmallow | Requires `sqlalchemy` |
| `socketio` | Flask-SocketIO | `runserver` uses `socketio.run()` automatically. Only same-origin connections are allowed by default; set `SOCKETIO_CORS_ORIGINS` (comma-separated) in `.env` for a frontend on another origin. Handlers go in `apps/<name>/events.py` |
| `debugtoolbar` | Flask-DebugToolbar | Dev dependency, active only when `DEBUG=True` |
| `talisman` | Flask-Talisman | HTTPS forced in production |
| `compress` | Flask-Compress | |

Dependencies are resolved automatically (`add admin` also adds `login` and `sqlalchemy`).
Add a new extension by appending one `Extension(...)` entry to `src/flaskforge/registry.py`.

### Admin panel

On a fresh project, create and apply the initial database migration before creating an admin:

```bash
python manage.py add admin migrate
python manage.py makemigrations -m "accounts"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
# sign in at /accounts/login, then open /admin/
```

If the accounts migration has already been applied, skip `makemigrations` and `migrate`.

Register models of your own apps in `apps/<name>/admin.py` (generated automatically by
`startapp` when `admin` is installed). Always use `SecureModelView` from `core/admin_views.py`:
a bare Flask-Admin view has no access control. Anonymous visitors are redirected to the login
page and signed-in non-admins get `403`.

If Flask-Babel is installed in your environment, also run `add babel`: Flask-Admin uses it
automatically and it must be initialised.

## How it works

`add` inserts code above the `# forge:...` marker comments in `core/extensions.py` and
`config/settings.py` - please keep those comments. Operations are idempotent (running the same
command twice changes nothing) and existing files are never overwritten without `--force`.
Project metadata lives in `.flaskforge.json`. `add --force` does not reinstall or reconfigure extensions already recorded there.

## Development

```bash
git clone https://github.com/dvrone/flaskforge.git && cd flaskforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

CI runs the test suite on Python 3.9-3.13, builds and installs the package in a clean
environment, and scaffolds a full-preset project with its own tests. The workflow runs on pushes
to `main` and on pull requests.

### Releasing

```bash
# bump the version in pyproject.toml and src/flaskforge/__init__.py, then:
rm -rf dist && python -m build && twine upload dist/*
git commit -am "Release X.Y.Z" && git tag vX.Y.Z && git push origin main --tags
```

## License

See [LICENSE](https://github.com/dvrone/flaskforge/blob/main/LICENSE).