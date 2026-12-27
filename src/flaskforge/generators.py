"""The actual work behind startproject / startapp / add."""

from __future__ import annotations

import re
import secrets
import subprocess
import sys
from pathlib import Path

import click

from . import __version__
from .naming import class_name_for, title_for
from .registry import EXTENSIONS, PRESETS, Extension, resolve_key
from .scaffold import (
    MANIFEST,
    TEMPLATES_DIR,
    Project,
    add_requirements,
    inject,
    merge_lines,
    parse_env,
    render,
    set_env,
    write_file,
)

RESERVED_APP_NAMES = {
    "core", "config", "apps", "tests", "templates", "static", "migrations",
    "instance", "flask", "manage", "wsgi", "venv",
}
_PROJECT_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")


# --------------------------------------------------------------------------- helpers
def _ctx(project: Project, **extra) -> dict:
    return {
        "project": project.name,
        "project_slug": project.slug,
        "ext": set(project.extensions),
        **extra,
    }


def _render_files(project: Project, files, ctx: dict, force: bool = False) -> None:
    for template, dest in files:
        write_file(project.root / dest, render(template, ctx), root=project.root, force=force)


def _pip_install(args: list) -> None:
    cmd = [sys.executable, "-m", "pip", "install", *args]
    click.secho("  run      " + " ".join(cmd), fg="cyan")
    try:
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError as exc:
        raise click.ClickException(
            f"pip failed (exit {exc.returncode}). Nothing was changed in your project."
        ) from exc


def register_app(project: Project, dotted: str) -> None:
    """Add ``dotted`` to INSTALLED_APPS (settings file + manifest)."""
    inject(project.root / "config" / "settings.py", "# forge:apps", [f'"{dotted}",'])
    if dotted not in project.apps:
        project.apps.append(dotted)


# --------------------------------------------------------------------------- startproject
def parse_with(values) -> list:
    keys = []
    for value in values:
        for part in value.split(","):
            if part.strip():
                try:
                    keys.append(resolve_key(part))
                except KeyError as exc:
                    raise click.ClickException(exc.args[0]) from exc
    return keys


# Files that already exist in the target directory are handled, never clobbered:
KEEP_FILES = {"README.md", "AGENTS.md"}    # left exactly as they are
MERGE_LINES = {".gitignore"}               # missing entries are appended
MERGE_ENV = {".env", ".env.example"}       # missing KEY=value pairs are appended
_PRESERVED = KEEP_FILES | MERGE_LINES | MERGE_ENV


def _project_files() -> list:
    """(template name, destination path relative to the project root) for the base project."""
    base = TEMPLATES_DIR / "project"
    files = []
    for tpl in sorted(base.rglob("*.tpl")):
        rel = tpl.relative_to(base)
        parts = list(rel.parts)
        parts[-1] = parts[-1][: -len(".tpl")]
        parts = [("." + p[4:]) if p.startswith("dot_") else p for p in parts]
        files.append(("project/" + rel.as_posix(), "/".join(parts)))
    return files


def _planned_destinations(keys: list) -> list:
    """Every file `startproject` is going to write, including extension scaffolding."""
    stub = Project(Path("."), {"project": "x", "extensions": [], "apps": []})
    dests = [dest for _, dest in _project_files()] + [MANIFEST]
    dests += [dest for ext in _plan(stub, keys) for _, dest in ext.files]
    return dests


def _inspect_target(target: Path, dests: list) -> tuple:
    """Return (conflicts, blocked) for the planned files.

    conflicts: files that exist and would be overwritten (preserved/merged files excluded)
    blocked:   paths where a directory/file of the wrong kind is in the way (never overwritten)
    """
    conflicts, blocked = [], []
    for rel in dests:
        path = target / rel
        parents = [p for p in Path(rel).parents if str(p) != "."]
        if path.is_dir() or any((target / p).is_file() for p in parents):
            blocked.append(rel)
        elif path.exists() and rel not in _PRESERVED:
            conflicts.append(rel)
    return conflicts, blocked


def _report_dry_run(target: Path, dests: list, conflicts: list, blocked: list) -> None:
    keep = [d for d in dests if d in KEEP_FILES and (target / d).exists()]
    merge = [d for d in dests if d in MERGE_LINES | MERGE_ENV and (target / d).exists()]
    skip = set(keep) | set(merge)
    new = [d for d in dests if d not in skip and d not in conflicts and d not in blocked]
    click.secho(f"Dry run - nothing was written. Target: {target}", bold=True)
    click.echo(f"  would create   {len(new)} files")
    for label, items, color in (
        ("keep as is", keep, "yellow"),
        ("merge into", merge, "yellow"),
        ("OVERWRITE (needs --force)", conflicts, "red"),
        ("BLOCKED (in the way)", blocked, "red"),
    ):
        for item in items:
            click.secho(f"  {label:<26} {item}", fg=color)


def create_project(name: str, directory: str | None, preset: str, extra: list,
                   install: bool, force: bool, dry_run: bool = False) -> Project | None:
    target = Path(directory or (name if name != "." else ".")).resolve()
    display_name = target.name if name == "." else name
    if not _PROJECT_RE.match(display_name):
        raise click.ClickException(
            f"'{display_name}' is not a valid project name "
            "(letters, digits, '-' and '_'; must start with a letter)."
        )
    if target.exists() and not target.is_dir():
        raise click.ClickException(f"{target} exists and is not a directory.")

    keys = list(dict.fromkeys(PRESETS[preset] + extra))
    dests = _planned_destinations(keys)
    conflicts, blocked = _inspect_target(target, dests) if target.exists() else ([], [])

    if dry_run:
        _report_dry_run(target, dests, conflicts, blocked)
        return None
    if blocked:
        raise click.ClickException(
            f"Cannot create the project in {target}: a directory or file is in the way of:\n"
            + "\n".join(f"  {b}" for b in blocked)
            + "\nMove or rename it first (--force never replaces directories)."
        )
    if conflicts and not force:
        shown = "\n".join(f"  {c}" for c in conflicts)
        already = (
            f"{target} already contains a flaskforge project ({MANIFEST}).\n"
            if MANIFEST in conflicts else ""
        )
        raise click.ClickException(
            f"{already}These files already exist in {target} and would be overwritten:\n{shown}\n"
            "Nothing was written. Move them away, or re-run with --force to overwrite them "
            "(README.md, AGENTS.md, .gitignore and .env files are always preserved)."
        )
    if conflicts:
        click.secho(f"--force: overwriting {len(conflicts)} existing file(s)", fg="red")
    target.mkdir(parents=True, exist_ok=True)

    project = Project(target, {
        "flaskforge": __version__,
        "project": display_name,
        "extensions": [],
        "apps": ["apps.main"],
    })
    ctx = _ctx(project, secret_key=secrets.token_urlsafe(50))

    click.secho(f"Creating project '{display_name}' in {target}", bold=True)
    for tpl_name, rel in _project_files():
        path = target / rel
        content = render(tpl_name, ctx)
        if path.exists() and rel in KEEP_FILES:
            click.secho(f"  keep     {rel} (already exists, left untouched)", fg="yellow")
        elif path.exists() and rel in MERGE_LINES:
            added = merge_lines(path, content)
            click.secho(f"  merge    {rel} (+{len(added)} entries)" if added
                        else f"  keep     {rel} (already has every entry)", fg="yellow")
        elif path.exists() and rel in MERGE_ENV:
            added = set_env(path, parse_env(content))
            click.secho(f"  merge    {rel} (+{', '.join(added)})" if added
                        else f"  keep     {rel} (already has every key)", fg="yellow")
        else:
            write_file(path, content, root=target, force=True)  # conflicts were vetted above
    project.save()

    if keys:
        add_extensions(project, keys, install=False, force=force)

    if install:
        _pip_install(["-r", str(target / "requirements-dev.txt")])
    return project


# --------------------------------------------------------------------------- startapp
def validate_app_name(project: Project, name: str) -> None:
    import keyword

    if not name.isidentifier() or keyword.iskeyword(name) or name != name.lower() or name.startswith("_"):
        raise click.ClickException(
            f"'{name}' is not a valid app name - use lowercase snake_case (e.g. 'blog', 'user_profile')."
        )
    if name in RESERVED_APP_NAMES:
        raise click.ClickException(f"'{name}' is a reserved name, pick another one.")
    if (project.root / "apps" / name).exists():
        raise click.ClickException(f"apps/{name} already exists.")


def create_app(project: Project, name: str, api: bool = False, force: bool = False) -> None:
    validate_app_name(project, name)
    ctx = _ctx(
        project,
        app_name=name,
        class_name=class_name_for(name),  # singular: products -> Product
        app_title=title_for(name),  # plural heading: products -> Products
        api=api,
    )
    click.secho(f"Creating {'API ' if api else ''}app '{name}'", bold=True)
    exts = ctx["ext"]
    files = [
        ("app/__init__.py.tpl", f"apps/{name}/__init__.py"),
        ("app/views.py.tpl", f"apps/{name}/views.py"),
        ("app/models.py.tpl", f"apps/{name}/models.py"),
        ("app/test_app.py.tpl", f"tests/test_{name}.py"),
    ]
    if not api:
        files.append(("app/index.html.tpl", f"apps/{name}/templates/{name}/index.html"))
        if "wtf" in exts:
            files.append(("app/forms.py.tpl", f"apps/{name}/forms.py"))
    elif "marshmallow" in exts:
        files.append(("app/schemas.py.tpl", f"apps/{name}/schemas.py"))
    if "admin" in exts and "sqlalchemy" in exts:
        files.append(("app/admin.py.tpl", f"apps/{name}/admin.py"))
    _render_files(project, files, ctx, force)
    register_app(project, f"apps.{name}")
    project.save()
    prefix = f"/api/{name}" if api else f"/{name}"
    click.secho(f"  updated  config/settings.py (INSTALLED_APPS += apps.{name})", fg="green")
    click.echo(f"\nDone. Open {prefix}/ after `python manage.py runserver`.")
    if "migrate" in exts and "sqlalchemy" in exts:
        click.echo("Next: python manage.py makemigrations -m 'add " + name + "' && python manage.py migrate")


# --------------------------------------------------------------------------- add
def _plan(project: Project, keys: list) -> list:
    ordered: list = []
    seen = set(project.extensions)

    def visit(key: str) -> None:
        ext = EXTENSIONS[key]
        for dep in ext.requires:
            visit(dep)
        if key not in seen:
            seen.add(key)
            ordered.append(ext)

    for k in keys:
        visit(k)
    return ordered


def add_extensions(project: Project, keys: list, install: bool = True, force: bool = False) -> list:
    plan = _plan(project, keys)
    already = [k for k in keys if k in project.extensions]
    for k in already:
        click.secho(f"  {EXTENSIONS[k].title} is already installed.", fg="yellow")
    if not plan:
        return []

    if install:
        packages = [p for e in plan for p in e.packages]
        _pip_install(packages)

    for ext in plan:
        _apply_extension(project, ext, force)
    return [e.key for e in plan]


def _apply_extension(project: Project, ext: Extension, force: bool) -> None:
    root = project.root
    click.secho(f"Adding {ext.title}", bold=True)
    extpy = root / "core" / "extensions.py"
    settings = root / "config" / "settings.py"
    for p in (extpy, settings):
        if not p.exists():
            raise click.ClickException(f"{project.rel(p)} is missing - cannot add extensions.")

    inject(extpy, "# forge:imports", ext.imports)
    inject(extpy, "# forge:instances", ext.instances)
    inject(extpy, "# forge:init", ext.init)
    if ext.settings:
        inject(settings, "# forge:settings", [f"# {ext.title}", *ext.settings, ""])
    if ext.prod_settings:
        inject(settings, "# forge:prod-settings", list(ext.prod_settings))
    click.secho("  updated  core/extensions.py, config/settings.py", fg="green")

    if ext.env:
        for name in (".env", ".env.example"):
            set_env(root / name, ext.env)
    req = root / ("requirements-dev.txt" if ext.dev else "requirements.txt")
    add_requirements(req, ext.packages)

    project.extensions.append(ext.key)  # before rendering: templates may inspect `ext`
    _render_files(project, ext.files, _ctx(project), force)
    for dotted in ext.apps:
        register_app(project, dotted)
    project.save()
    if ext.notes:
        click.secho(f"  note     {ext.notes}", fg="cyan")
