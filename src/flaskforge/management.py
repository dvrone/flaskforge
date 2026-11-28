"""`python manage.py ...` - project-level commands (like Django's manage.py).

Built on flask.cli.FlaskGroup, so every built-in Flask command (shell, routes, run)
and every command registered by installed extensions (e.g. Flask-Migrate's `db`)
is available too.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import click
from flask.cli import FlaskGroup, with_appcontext

from .commands import PROJECT_COMMANDS
from .scaffold import Project


def _create_app():
    from core import create_app

    return create_app()


def _require(key: str) -> None:
    if key not in Project.find().extensions:
        raise click.ClickException(
            f"The '{key}' extension is not installed. Run: python manage.py add {key}"
        )


@click.command(help="Start the development server (autoreload + debugger in development).")
@click.option("-h", "--host", default="127.0.0.1", show_default=True)
@click.option("-p", "--port", default=8000, show_default=True, type=int)
@click.option("--debug/--no-debug", default=None, help="Defaults to the config's DEBUG.")
@click.option("--reload/--no-reload", default=None, help="Defaults to the debug value.")
def runserver(host, port, debug, reload):
    from core import extensions

    app = _create_app()
    debug = app.debug if debug is None else debug
    reload = debug if reload is None else reload
    socketio = getattr(extensions, "socketio", None)
    # FlaskGroup sets this flag, which makes app.run() a silent no-op ("Ignoring a call
    # to app.run()"). We *are* the server command, so clear it (also covers socketio.run).
    os.environ.pop("FLASK_RUN_FROM_CLI", None)
    if socketio is not None:
        socketio.run(app, host=host, port=port, debug=debug, use_reloader=reload,
                     allow_unsafe_werkzeug=True)
    else:
        app.run(host=host, port=port, debug=debug, use_reloader=reload)


@click.command(help="Create new migrations from model changes (runs `init` the first time).")
@click.option("-m", "--message", default=None, help="Migration message.")
@with_appcontext
def makemigrations(message):
    _require("migrate")
    import flask_migrate

    if not Path("migrations").exists():
        flask_migrate.init()
    flask_migrate.migrate(message=message)


@click.command(help="Apply database migrations.")
@click.option("--revision", default="head", show_default=True)
@with_appcontext
def migrate(revision):
    _require("migrate")
    import flask_migrate

    flask_migrate.upgrade(revision=revision)


@click.command(help="Roll back the last migration (or to --revision).")
@click.option("--revision", default="-1", show_default=True)
@with_appcontext
def rollback(revision):
    _require("migrate")
    import flask_migrate

    flask_migrate.downgrade(revision=revision)


@click.command(help="Load the app and report blueprints / routes (sanity check).")
def check():
    app = _create_app()
    rules = [r for r in app.url_map.iter_rules() if r.endpoint != "static"]
    click.secho(
        f"System check identified no issues ({len(app.blueprints)} blueprints, {len(rules)} routes).",
        fg="green",
    )


def execute_from_command_line(manage_file: str) -> None:
    root = Path(manage_file).resolve().parent
    os.chdir(root)
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    cli = FlaskGroup(
        create_app=_create_app,
        help="Project management utility (flaskforge). Run a command with --help for details.",
    )
    for cmd in (*PROJECT_COMMANDS, runserver, makemigrations, migrate, rollback, check):
        cli.add_command(cmd)
    cli.main(prog_name="python manage.py")
