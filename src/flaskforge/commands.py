"""Click commands shared by `flaskforge` and the generated `manage.py`."""

from __future__ import annotations

from pathlib import Path

import click

from .generators import add_extensions, create_app, create_project, parse_with
from .registry import EXTENSIONS, PRESETS, resolve_key
from .scaffold import Project


@click.command(help="Create a new Flask project (app factory, settings, blueprints, tests).")
@click.argument("name")
@click.argument("directory", required=False)
@click.option("--preset", type=click.Choice(sorted(PRESETS)), default="minimal", show_default=True,
              help="Ready-made extension bundle.")
@click.option("-e", "--with", "with_", multiple=True, metavar="EXT[,EXT]",
              help="Extra extensions (repeat or comma-separate). See `flaskforge extensions`.")
@click.option("--install/--no-install", default=False, show_default=True,
              help="pip install the project's requirements right away.")
@click.option("--force", is_flag=True,
              help="Overwrite existing files that clash with generated ones. README.md, .gitignore "
                   "and .env files are always preserved/merged, directories are never replaced.")
@click.option("--dry-run", is_flag=True, help="Show what would happen (and any conflicts); write nothing.")
def startproject(name, directory, preset, with_, install, force, dry_run):
    """Works in an existing directory too (e.g. a fresh git clone): files that do not
    clash are added, README.md is kept, .gitignore/.env are merged, and clashes abort
    before anything is written."""
    project = create_project(name, directory, preset, parse_with(with_), install, force, dry_run)
    if project is None:
        return
    here = Path(directory or name).resolve() == Path.cwd().resolve()
    cd = "" if here else f"  cd {directory or name}\n"
    click.secho("\nProject ready. Next steps:", bold=True)
    click.echo(
        f"{cd}"
        "  python -m venv .venv && source .venv/bin/activate\n"
        "  pip install -r requirements-dev.txt   # + flaskforge itself for manage.py\n"
        "  python manage.py runserver"
    )


@click.command(help="Create a new app (blueprint package) inside apps/ and register it.")
@click.argument("name")
@click.option("--api", is_flag=True, help="JSON API blueprint mounted at /api/<name>.")
@click.option("--force", is_flag=True)
def startapp(name, api, force):
    create_app(Project.find(), name, api=api, force=force)


@click.command(help="Install and wire up Flask extensions, e.g. `add sqlalchemy login mail`.")
@click.argument("names", nargs=-1, required=True)
@click.option("--install/--no-install", default=True, show_default=True,
              help="Run pip install for the extension packages.")
@click.option("--force", is_flag=True, help="Overwrite scaffolded files that already exist.")
def add(names, install, force):
    try:
        keys = [resolve_key(n) for n in names]
    except KeyError as exc:
        raise click.ClickException(exc.args[0]) from exc
    done = add_extensions(Project.find(), list(dict.fromkeys(keys)), install=install, force=force)
    if done:
        click.secho("\nDone: " + ", ".join(done), bold=True)


@click.command(name="extensions", help="List supported extensions and what is installed.")
def list_extensions():
    try:
        installed = set(Project.find().extensions)
    except click.ClickException:
        installed = set()
    width = max(len(k) for k in EXTENSIONS)
    for key, ext in EXTENSIONS.items():
        mark = click.style("[x]", fg="green") if key in installed else "[ ]"
        click.echo(f"{mark} {key.ljust(width)}  {ext.title:<20} {ext.description}")
    click.echo("\nPresets: " + "; ".join(f"{p} = {', '.join(v) or '-'}" for p, v in PRESETS.items()))


PROJECT_COMMANDS = [startapp, add, list_extensions]
