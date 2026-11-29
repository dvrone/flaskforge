import compileall
import json

import pytest
from click.testing import CliRunner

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


def test_startproject_refuses_non_empty_dir(runner, tmp_path):
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "x.txt").write_text("hi")
    result = runner.invoke(cli, ["startproject", "demo", str(tmp_path / "demo")])
    assert result.exit_code != 0 and "not empty" in result.output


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
