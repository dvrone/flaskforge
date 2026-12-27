import compileall
import json

import pytest
from click.testing import CliRunner

from flaskforge import __version__
from flaskforge.cli import cli
from flaskforge.registry import EXTENSIONS, PRESETS, resolve_key


@pytest.fixture()
def runner():
    return CliRunner()


def invoke(runner, *args):
    result = runner.invoke(cli, list(args), catch_exceptions=False)
    return result


def make_project(runner, tmp_path, *args):
    result = invoke(runner, "startproject", "demo", str(tmp_path / "demo"), *args)
    assert result.exit_code == 0, result.output
    return tmp_path / "demo"


def test_resolve_key_aliases():
    assert resolve_key("Flask-SQLAlchemy") == "sqlalchemy"
    assert resolve_key("flask_login") == "login"
    assert resolve_key("flask-jwt-extended") == "jwt"
    assert resolve_key("db") == "sqlalchemy"
    with pytest.raises(KeyError, match="Did you mean 'sqlalchemy'"):
        resolve_key("sqlalchmy")


def test_presets_only_reference_known_extensions():
    for keys in PRESETS.values():
        assert all(k in EXTENSIONS for k in keys)
    for ext in EXTENSIONS.values():
        assert all(r in EXTENSIONS for r in ext.requires)


def test_startproject_minimal_layout(runner, tmp_path):
    root = make_project(runner, tmp_path)
    for rel in [
        "manage.py", "wsgi.py", ".env", ".env.example", ".gitignore", "Dockerfile",
        "config/settings.py", "core/__init__.py", "core/extensions.py",
        "apps/main/views.py", "templates/base.html", "tests/conftest.py",
    ]:
        assert (root / rel).exists(), rel
    manifest = json.loads((root / ".flaskforge.json").read_text())
    assert manifest["extensions"] == [] and manifest["apps"] == ["apps.main"]
    assert "SECRET_KEY=change-me" in (root / ".env.example").read_text()
    assert "change-me" not in (root / ".env").read_text()
    assert compileall.compile_dir(str(root), quiet=1)


def test_add_extension_is_idempotent_and_resolves_requires(runner, tmp_path, monkeypatch):
    root = make_project(runner, tmp_path)
    monkeypatch.chdir(root)
    invoke(runner, "add", "--no-install", "migrate")  # pulls in sqlalchemy first
    ext_py = (root / "core/extensions.py").read_text()
    assert ext_py.index("db = SQLAlchemy()") < ext_py.index("migrate = Migrate()")
    assert ext_py.index("db.init_app(app)") < ext_py.index("migrate.init_app(app, db)")

    before = {p: (root / p).read_text() for p in ["core/extensions.py", "config/settings.py", ".env"]}
    result = invoke(runner, "add", "--no-install", "migrate", "sqlalchemy")
    assert "already installed" in result.output
    assert before == {p: (root / p).read_text() for p in before}

    manifest = json.loads((root / ".flaskforge.json").read_text())
    assert manifest["extensions"] == ["sqlalchemy", "migrate"]
    reqs = (root / "requirements.txt").read_text().lower()
    assert "flask-sqlalchemy" in reqs and "flask-migrate" in reqs
    assert (root / "core/mixins.py").exists()


def test_login_scaffolds_accounts_app(runner, tmp_path, monkeypatch):
    root = make_project(runner, tmp_path, "--preset", "web")
    assert '"apps.accounts",' in (root / "config/settings.py").read_text()
    assert (root / "apps/accounts/models.py").exists()
    assert (root / "tests/test_accounts.py").exists()
    assert compileall.compile_dir(str(root), quiet=1)


def test_full_preset_generates_valid_python(runner, tmp_path):
    root = make_project(runner, tmp_path, "--preset", "full", "-e", "socketio,talisman")
    assert compileall.compile_dir(str(root), quiet=1)
    assert "FORCE_HTTPS" in (root / "config/settings.py").read_text()
    dev = (root / "requirements-dev.txt").read_text().lower()
    assert "flask-debugtoolbar" in dev
    assert "flask-debugtoolbar" not in (root / "requirements.txt").read_text().lower()


def test_startapp_registers_and_validates(runner, tmp_path, monkeypatch):
    root = make_project(runner, tmp_path, "--preset", "api")
    monkeypatch.chdir(root / "core")  # works from any subdirectory
    assert invoke(runner, "startapp", "blog_posts", "--api").exit_code == 0
    assert '"apps.blog_posts",' in (root / "config/settings.py").read_text()
    assert (root / "apps/blog_posts/schemas.py").exists()
    assert (root / "tests/test_blog_posts.py").exists()
    assert compileall.compile_dir(str(root), quiet=1)

    for bad in ["Blog", "core", "class", "1app", "_x"]:
        assert runner.invoke(cli, ["startapp", bad]).exit_code != 0
    assert runner.invoke(cli, ["startapp", "blog_posts"]).exit_code != 0  # exists


def test_commands_outside_project_fail_cleanly(runner, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(cli, ["startapp", "blog"])
    assert result.exit_code != 0 and "Not inside a flaskforge project" in result.output


def test_missing_marker_gives_actionable_error(runner, tmp_path, monkeypatch):
    root = make_project(runner, tmp_path)
    monkeypatch.chdir(root)
    path = root / "core/extensions.py"
    path.write_text(path.read_text().replace("# forge:instances", ""))
    result = runner.invoke(cli, ["add", "--no-install", "cache"])
    assert result.exit_code != 0 and "forge:instances" in result.output


def test_add_admin_pulls_login_and_secures_views(runner, tmp_path, monkeypatch):
    root = make_project(runner, tmp_path)
    monkeypatch.chdir(root)
    invoke(runner, "add", "--no-install", "admin")
    manifest = json.loads((root / ".flaskforge.json").read_text())
    assert manifest["extensions"] == ["sqlalchemy", "login", "admin"]
    ext_py = (root / "core/extensions.py").read_text()
    assert "SecureAdminIndexView()" in ext_py
    views = (root / "core/admin_views.py").read_text()
    assert "is_admin" in views and "inaccessible_callback" in views
    assert (root / "apps/accounts/admin.py").exists()
    assert "Flask-Admin>=2.0" in (root / "requirements.txt").read_text()

    # new apps get an admin.py with a non-clashing endpoint
    invoke(runner, "startapp", "notes")
    admin_py = (root / "apps/notes/admin.py").read_text()
    assert 'endpoint="admin_notes"' in admin_py
    assert compileall.compile_dir(str(root), quiet=1)


def test_generated_readme_and_requirements(runner, tmp_path):
    root = make_project(runner, tmp_path)
    assert "flaskforge-cli" in (root / "requirements-dev.txt").read_text()
    readme = (root / "README.md").read_text()
    assert "Getting started" in readme and "cp .env.example" not in readme


def test_startapp_uses_singular_classes_but_keeps_plural_names(runner, tmp_path, monkeypatch):
    """Acceptance criteria of issue #1."""
    root = make_project(runner, tmp_path, "--preset", "web", "-e", "marshmallow,admin")
    monkeypatch.chdir(root)
    assert invoke(runner, "startapp", "products").exit_code == 0

    # plural directory, template directory, URL prefix, blueprint and test file names
    assert (root / "apps/products").is_dir()
    assert not (root / "apps/product").exists()
    assert (root / "apps/products/templates/products/index.html").exists()
    assert (root / "tests/test_products.py").exists()
    views = (root / "apps/products/views.py").read_text()
    assert 'Blueprint("products"' in views and 'url_prefix="/products"' in views
    assert '"apps.products",' in (root / "config/settings.py").read_text()

    # singular classes
    models = (root / "apps/products/models.py").read_text()
    assert "class Product(TimestampMixin, db.Model):" in models
    assert "class Products" not in models
    assert "class ProductForm(FlaskForm):" in (root / "apps/products/forms.py").read_text()
    assert "from .models import Product\n" in (root / "apps/products/admin.py").read_text()

    # plural headings in the UI
    index = (root / "apps/products/templates/products/index.html").read_text()
    assert "<h1>Products</h1>" in index
    assert compileall.compile_dir(str(root), quiet=1)


def test_startapp_api_singular_model_and_schema(runner, tmp_path, monkeypatch):
    root = make_project(runner, tmp_path, "--preset", "api")
    monkeypatch.chdir(root)
    invoke(runner, "startapp", "blog_categories", "--api")
    assert (root / "apps/blog_categories").is_dir()
    assert "class BlogCategory(TimestampMixin" in (root / "apps/blog_categories/models.py").read_text()
    assert "class BlogCategorySchema" in (root / "apps/blog_categories/schemas.py").read_text()
    assert 'url_prefix="/api/blog_categories"' in (root / "apps/blog_categories/views.py").read_text()


# --------------------------------------------------------------------------- issue #2
def _existing_repo(tmp_path, **files):
    """A fresh `git clone`-like directory: .git/, README.md, LICENSE and a few extras."""
    repo = tmp_path / "flask-notes-app"
    (repo / ".git").mkdir(parents=True)
    (repo / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
    (repo / "README.md").write_text("# flask-notes-app\nMy notes\n")
    (repo / "LICENSE").write_text("MIT\n")
    for rel, content in files.items():
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    return repo


def _tree(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_startproject_in_existing_repo_preserves_files(runner, tmp_path, monkeypatch):
    """The workflow from the issue: `flaskforge startproject flask_notes . --preset web`."""
    repo = _existing_repo(
        tmp_path,
        **{".gitignore": "node_modules/\n.venv/\n", ".env": "MY_TOKEN=abc\n", "notes.txt": "keep me\n"},
    )
    monkeypatch.chdir(repo)
    result = invoke(runner, "startproject", "flask_notes", ".", "--preset", "web")
    assert result.exit_code == 0, result.output

    # untouched
    assert (repo / "README.md").read_text() == "# flask-notes-app\nMy notes\n"
    assert (repo / "LICENSE").read_text() == "MIT\n"
    assert (repo / "notes.txt").read_text() == "keep me\n"
    assert (repo / ".git" / "HEAD").read_text() == "ref: refs/heads/main\n"
    # merged, existing content first
    gitignore = (repo / ".gitignore").read_text()
    assert gitignore.startswith("node_modules/\n.venv/\n")
    assert "__pycache__/" in gitignore and gitignore.count(".venv/") == 1
    env = (repo / ".env").read_text()
    assert env.startswith("MY_TOKEN=abc\n") and "SECRET_KEY=" in env and "DATABASE_URL" in env
    # the project itself was generated
    assert (repo / "manage.py").exists() and (repo / "apps/accounts/models.py").exists()
    assert json.loads((repo / ".flaskforge.json").read_text())["project"] == "flask_notes"
    assert "cd ." not in result.output
    assert compileall.compile_dir(str(repo / "apps"), quiet=1)


def test_merge_is_idempotent_for_gitignore_and_env(runner, tmp_path, monkeypatch):
    repo = _existing_repo(tmp_path)
    monkeypatch.chdir(repo)
    invoke(runner, "startproject", "demo", ".")
    first = {p: (repo / p).read_text() for p in [".gitignore", ".env", ".env.example"]}
    invoke(runner, "startproject", "demo", ".", "--force")  # same project again
    again = {p: (repo / p).read_text() for p in first}
    assert first[".gitignore"] == again[".gitignore"]
    assert first[".env"] == again[".env"]  # the SECRET_KEY is not regenerated


def test_conflicts_abort_before_writing_anything(runner, tmp_path, monkeypatch):
    repo = _existing_repo(tmp_path, **{"manage.py": "print('mine')\n", "config/settings.py": "X = 1\n"})
    before = _tree(repo)
    monkeypatch.chdir(repo)
    result = runner.invoke(cli, ["startproject", "demo", ".", "--preset", "web"])
    assert result.exit_code != 0
    assert "manage.py" in result.output and "config/settings.py" in result.output
    assert "--force" in result.output and "Nothing was written" in result.output
    assert _tree(repo) == before  # atomic: not a single file was created or changed


def test_extension_scaffold_conflicts_are_detected_up_front(runner, tmp_path, monkeypatch):
    repo = _existing_repo(tmp_path, **{"apps/accounts/models.py": "# mine\n"})
    before = _tree(repo)
    monkeypatch.chdir(repo)
    result = runner.invoke(cli, ["startproject", "demo", ".", "--preset", "web"])
    assert result.exit_code != 0 and "apps/accounts/models.py" in result.output
    assert _tree(repo) == before
    # without the login extension there is no clash
    assert runner.invoke(cli, ["startproject", "demo", "."]).exit_code == 0


def test_force_overwrites_conflicts_but_keeps_readme(runner, tmp_path, monkeypatch):
    repo = _existing_repo(tmp_path, **{"manage.py": "print('mine')\n"})
    monkeypatch.chdir(repo)
    result = invoke(runner, "startproject", "demo", ".", "--force")
    assert result.exit_code == 0
    assert "overwriting 1 existing file" in result.output
    assert "print('mine')" not in (repo / "manage.py").read_text()
    assert (repo / "README.md").read_text() == "# flask-notes-app\nMy notes\n"


def test_directory_in_the_way_is_never_replaced(runner, tmp_path, monkeypatch):
    repo = _existing_repo(tmp_path)
    (repo / "manage.py").mkdir()
    (repo / "manage.py" / "keep.txt").write_text("x")
    monkeypatch.chdir(repo)
    for args in (["startproject", "demo", "."], ["startproject", "demo", ".", "--force"]):
        result = runner.invoke(cli, args)
        assert result.exit_code != 0 and "in the way" in result.output
    assert (repo / "manage.py" / "keep.txt").exists()
    assert not (repo / "config").exists()


def test_existing_flaskforge_project_needs_force(runner, tmp_path, monkeypatch):
    root = make_project(runner, tmp_path)
    result = runner.invoke(cli, ["startproject", "demo", str(root)])
    assert result.exit_code != 0 and "already contains a flaskforge project" in result.output


def test_dry_run_writes_nothing(runner, tmp_path, monkeypatch):
    repo = _existing_repo(tmp_path, **{"manage.py": "print('mine')\n", ".gitignore": "x\n"})
    before = _tree(repo)
    monkeypatch.chdir(repo)
    result = invoke(runner, "startproject", "demo", ".", "--preset", "web", "--dry-run")
    assert result.exit_code == 0
    assert "nothing was written" in result.output
    assert "OVERWRITE" in result.output and "manage.py" in result.output
    assert "keep as is" in result.output and "README.md" in result.output
    assert "merge into" in result.output and ".gitignore" in result.output
    assert _tree(repo) == before
    # a dry run also works for a directory that does not exist yet
    fresh = invoke(runner, "startproject", "demo", str(tmp_path / "new"), "--dry-run")
    assert fresh.exit_code == 0 and not (tmp_path / "new").exists()


def test_startproject_uses_directory_name_with_dot(runner, tmp_path, monkeypatch):
    repo = _existing_repo(tmp_path)
    monkeypatch.chdir(repo)
    assert invoke(runner, "startproject", ".").exit_code == 0
    assert json.loads((repo / ".flaskforge.json").read_text())["project"] == "flask-notes-app"


def test_cli_help_and_version(runner):
    help_result = invoke(runner, "--help")
    assert help_result.exit_code == 0, help_result.output
    for command in ("startproject", "startapp", "add", "extensions"):
        assert f"  {command} " in help_result.output

    version_result = invoke(runner, "--version")
    assert version_result.exit_code == 0, version_result.output
    assert version_result.output.strip() == f"flaskforge, version {__version__}"


@pytest.mark.parametrize("preset", sorted(PRESETS))
def test_startproject_records_preset_extensions(runner, tmp_path, preset):
    root = make_project(runner, tmp_path, "--preset", preset)
    manifest = json.loads((root / ".flaskforge.json").read_text())
    assert sorted(manifest["extensions"]) == sorted(PRESETS[preset])


@pytest.mark.parametrize(
    ("name", "options", "message"),
    [
        ("1demo", [], "not a valid project name"),
        ("demo", ["--preset", "unknown"], "Invalid value for '--preset'"),
        ("demo", ["--with", "nonexistent-extension"], "Unknown extension"),
    ],
)
def test_startproject_rejects_invalid_inputs_without_writing(
    runner, tmp_path, name, options, message
):
    target = tmp_path / "project"
    result = invoke(runner, "startproject", name, str(target), *options)
    assert result.exit_code != 0
    assert message in result.output
    assert not target.exists()


def test_startapp_registers_in_manifest_and_settings(runner, tmp_path, monkeypatch):
    root = make_project(runner, tmp_path)
    monkeypatch.chdir(root)
    result = invoke(runner, "startapp", "notes")
    assert result.exit_code == 0, result.output
    manifest = json.loads((root / ".flaskforge.json").read_text())
    assert manifest["apps"] == ["apps.main", "apps.notes"]
    assert (root / "config/settings.py").read_text().count('"apps.notes",') == 1


# --------------------------------------------------------------------------- AGENTS.md
def test_generated_project_has_agents_md(runner, tmp_path):
    root = make_project(runner, tmp_path, "--preset", "web")
    agents = (root / "AGENTS.md").read_text()
    assert agents.startswith("# AGENTS.md - demo")
    for must_mention in ("# forge:", "manage.py startapp", "manage.py add", "manage.py test", "SecureModelView"):
        assert must_mention in agents
    assert "[[" not in agents and "[%" not in agents  # fully rendered


def test_existing_agents_md_is_preserved(runner, tmp_path, monkeypatch):
    repo = _existing_repo(tmp_path, **{"AGENTS.md": "my own rules\n"})
    monkeypatch.chdir(repo)
    result = invoke(runner, "startproject", "demo", ".")
    assert result.exit_code == 0
    assert (repo / "AGENTS.md").read_text() == "my own rules\n"
    assert "keep     AGENTS.md" in result.output


def test_socketio_requirement_keeps_python39_working(runner, tmp_path, monkeypatch):
    """simple-websocket 1.3.x breaks Flask-SocketIO on Python 3.9; the marker pins it there only."""
    root = make_project(runner, tmp_path)
    monkeypatch.chdir(root)
    invoke(runner, "add", "--no-install", "socketio")
    reqs = (root / "requirements.txt").read_text()
    assert "Flask-SocketIO" in reqs
    assert 'simple-websocket<1.3; python_version < "3.10"' in reqs
    invoke(runner, "add", "--no-install", "socketio")  # idempotent
    assert (root / "requirements.txt").read_text().count("simple-websocket") == 1
