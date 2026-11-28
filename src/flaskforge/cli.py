"""Entry point of the global `flaskforge` command (like `django-admin`)."""

from __future__ import annotations

import click

from . import __version__
from .commands import PROJECT_COMMANDS, startproject


@click.group(help="Django-like scaffolding for large Flask projects.")
@click.version_option(__version__, prog_name="flaskforge")
def cli():
    pass


cli.add_command(startproject)
for _cmd in PROJECT_COMMANDS:
    cli.add_command(_cmd)


def main() -> None:
    cli(prog_name="flaskforge")
