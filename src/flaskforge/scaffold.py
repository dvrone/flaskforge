"""Low-level helpers: template rendering, safe file writing, marker injection."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import click
from jinja2 import Environment, FileSystemLoader, StrictUndefined

TEMPLATES_DIR = Path(__file__).parent / "templates"
MANIFEST = ".flaskforge.json"

# Custom delimiters so generated HTML (which uses {{ }} / {% %}) passes through untouched.
_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    block_start_string="[%",
    block_end_string="%]",
    variable_start_string="[[",
    variable_end_string="]]",
    comment_start_string="[#",
    comment_end_string="#]",
    keep_trailing_newline=True,
    trim_blocks=True,
    lstrip_blocks=True,
    undefined=StrictUndefined,
)


def render(template: str, ctx: dict) -> str:
    return _env.get_template(template).render(**ctx)


# --------------------------------------------------------------------------- project
@dataclass
class Project:
    root: Path
    data: dict

    @classmethod
    def find(cls, start: Path | None = None) -> "Project":
        cur = (start or Path.cwd()).resolve()
        for directory in (cur, *cur.parents):
            manifest = directory / MANIFEST
            if manifest.is_file():
                return cls(directory, json.loads(manifest.read_text(encoding="utf-8")))
        raise click.ClickException(
            f"Not inside a flaskforge project ({MANIFEST} not found). "
            "Run `flaskforge startproject <name>` first."
        )

    @property
    def name(self) -> str:
        return self.data["project"]

    @property
    def slug(self) -> str:
        return re.sub(r"[^a-z0-9_]+", "_", self.name.lower()).strip("_")

    @property
    def extensions(self) -> list:
        return self.data.setdefault("extensions", [])

    @property
    def apps(self) -> list:
        return self.data.setdefault("apps", [])

    def save(self) -> None:
        (self.root / MANIFEST).write_text(
            json.dumps(self.data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    def rel(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.root).as_posix()
        except ValueError:
            return str(path)


# --------------------------------------------------------------------------- files
def write_file(target: Path, content: str, *, root: Path, force: bool = False) -> str:
    """Write a file, never clobbering existing work unless ``force`` is given."""
    rel = target.resolve().relative_to(root.resolve()).as_posix()
    existed = target.exists()
    if existed and not force:
        click.secho(f"  skip     {rel} (already exists, use --force to overwrite)", fg="yellow")
        return "skipped"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    click.secho(f"  {'update' if existed else 'create'}   {rel}", fg="green")
    return "updated" if existed else "created"


def inject(path: Path, marker: str, lines: Sequence[str]) -> bool:
    """Insert ``lines`` just above the ``marker`` comment, keeping its indentation.

    Idempotent: nothing happens if the exact block is already in the file.
    """
    lines = [l for l in lines]
    if not lines:
        return False
    text = path.read_text(encoding="utf-8")
    src = text.splitlines()
    for idx, line in enumerate(src):
        if line.strip() == marker:
            indent = line[: len(line) - len(line.lstrip())]
            break
    else:
        raise click.ClickException(
            f"Marker '{marker}' not found in {path.name}. Re-add the marker comment "
            "(it tells flaskforge where to insert code) and run the command again."
        )
    block = [(indent + l) if l else "" for l in lines]
    if "\n".join(block) in text:
        return False
    src[idx:idx] = block
    path.write_text("\n".join(src) + "\n", encoding="utf-8")
    return True


def parse_env(text: str) -> list:
    """``KEY=value`` lines of a dotenv-style text as (key, value) pairs."""
    pairs = []
    for line in text.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            pairs.append((key.strip(), value))
    return pairs


def merge_lines(path: Path, text: str) -> list:
    """Append the non-comment lines of ``text`` that ``path`` does not have yet.

    Used for files like .gitignore: existing content is never touched, only
    missing entries are added at the end. Returns the lines that were added.
    """
    existing = path.read_text(encoding="utf-8")
    have = {l.strip() for l in existing.splitlines()}
    missing = [l for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#") and l.strip() not in have]
    if not missing:
        return []
    if existing and not existing.endswith("\n"):
        existing += "\n"
    path.write_text(existing + "\n# Added by flaskforge\n" + "\n".join(missing) + "\n", encoding="utf-8")
    return missing


def set_env(path: Path, pairs: Iterable[tuple]) -> list:
    """Append KEY=value lines that are not defined yet. Returns the added keys."""
    existing = path.read_text(encoding="utf-8") if path.exists() else ""
    keys = {
        l.split("=", 1)[0].strip()
        for l in existing.splitlines()
        if "=" in l and not l.lstrip().startswith("#")
    }
    added = [(k, v) for k, v in pairs if k not in keys]
    if not added:
        return []
    if existing and not existing.endswith("\n"):
        existing += "\n"
    path.write_text(existing + "\n".join(f"{k}={v}" for k, v in added) + "\n", encoding="utf-8")
    return [k for k, _ in added]


def _norm(pkg: str) -> str:
    return re.split(r"[<>=!~\[; ]", pkg.strip(), maxsplit=1)[0].lower().replace("_", "-")


def add_requirements(path: Path, packages: Iterable[str]) -> None:
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    have = {
        _norm(l)
        for l in text.splitlines()
        if l.strip() and not l.lstrip().startswith(("#", "-"))
    }
    new = [p for p in packages if _norm(p) not in have]
    if not new:
        return
    if text and not text.endswith("\n"):
        text += "\n"
    path.write_text(text + "\n".join(new) + "\n", encoding="utf-8")
