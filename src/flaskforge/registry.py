"""Catalogue of supported Flask extensions.

Every entry describes *what* has to be changed in a generated project when the
extension is added (`python manage.py add <key>`):

* ``imports`` / ``instances`` / ``init`` -> injected into ``core/extensions.py``
* ``settings`` / ``prod_settings``       -> injected into ``config/settings.py``
* ``env``                                -> appended to ``.env`` and ``.env.example``
* ``files``                              -> rendered templates (template, destination)
* ``apps``                               -> appended to ``INSTALLED_APPS``

To support a new extension, add one ``Extension(...)`` entry below.
"""

from __future__ import annotations

import difflib
from dataclasses import dataclass


@dataclass(frozen=True)
class Extension:
    key: str
    title: str
    description: str
    packages: tuple = ()
    imports: tuple = ()
    instances: tuple = ()
    init: tuple = ()
    settings: tuple = ()
    prod_settings: tuple = ()
    env: tuple = ()  # ((KEY, value), ...)
    requires: tuple = ()
    files: tuple = ()  # ((template, destination), ...)
    apps: tuple = ()
    dev: bool = False  # packages go to requirements-dev.txt
    notes: str = ""


_ALL = [
    Extension(
        key="sqlalchemy",
        title="Flask-SQLAlchemy",
        description="ORM + database session (db), TimestampMixin in core/mixins.py",
        packages=("Flask-SQLAlchemy",),
        imports=("from flask_sqlalchemy import SQLAlchemy",),
        instances=("db = SQLAlchemy()",),
        init=("db.init_app(app)",),
        settings=(
            'SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///app.db")',
            "SQLALCHEMY_TRACK_MODIFICATIONS = False",
        ),
        env=(("DATABASE_URL", "sqlite:///app.db"),),
        files=(("ext/sqlalchemy/mixins.py.tpl", "core/mixins.py"),),
        notes="Define models in apps/<name>/models.py - they are auto-imported.",
    ),
    Extension(
        key="migrate",
        title="Flask-Migrate",
        description="Alembic migrations: manage.py makemigrations / migrate",
        packages=("Flask-Migrate",),
        imports=("from flask_migrate import Migrate",),
        instances=("migrate = Migrate()",),
        init=("migrate.init_app(app, db)",),
        requires=("sqlalchemy",),
        notes="Use: python manage.py makemigrations -m 'msg' && python manage.py migrate",
    ),
    Extension(
        key="login",
        title="Flask-Login",
        description="Session auth: scaffolds apps/accounts (User, login, register, createsuperuser)",
        packages=("Flask-Login",),
        imports=("from flask_login import LoginManager",),
        instances=("login_manager = LoginManager()",),
        init=(
            "login_manager.init_app(app)",
            'login_manager.login_view = "accounts.login"',
            'login_manager.login_message_category = "warning"',
        ),
        requires=("sqlalchemy",),
        files=(
            ("ext/login/__init__.py.tpl", "apps/accounts/__init__.py"),
            ("ext/login/models.py.tpl", "apps/accounts/models.py"),
            ("ext/login/views.py.tpl", "apps/accounts/views.py"),
            ("ext/login/commands.py.tpl", "apps/accounts/commands.py"),
            ("ext/login/_csrf.html.tpl", "apps/accounts/templates/accounts/_csrf.html"),
            ("ext/login/login.html.tpl", "apps/accounts/templates/accounts/login.html"),
            ("ext/login/register.html.tpl", "apps/accounts/templates/accounts/register.html"),
            ("ext/login/profile.html.tpl", "apps/accounts/templates/accounts/profile.html"),
            ("ext/login/test_accounts.py.tpl", "tests/test_accounts.py"),
        ),
        apps=("apps.accounts",),
        notes="Create an admin user: python manage.py createsuperuser",
    ),
    Extension(
        key="wtf",
        title="Flask-WTF",
        description="Forms + global CSRF protection (csrf). /api/* blueprints are exempt",
        packages=("Flask-WTF",),
        imports=("from flask_wtf.csrf import CSRFProtect",),
        instances=("csrf = CSRFProtect()",),
        init=("csrf.init_app(app)",),
        notes='In HTML forms add: <input type="hidden" name="csrf_token" value="{{ csrf_token() }}">',
    ),
    Extension(
        key="mail",
        title="Flask-Mail",
        description="Send e-mail (mail)",
        packages=("Flask-Mail",),
        imports=("from flask_mail import Mail",),
        instances=("mail = Mail()",),
        init=("mail.init_app(app)",),
        settings=(
            'MAIL_SERVER = os.getenv("MAIL_SERVER", "localhost")',
            'MAIL_PORT = int(os.getenv("MAIL_PORT", "25"))',
            'MAIL_USE_TLS = os.getenv("MAIL_USE_TLS", "0") == "1"',
            'MAIL_USERNAME = os.getenv("MAIL_USERNAME")',
            'MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")',
            'MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER", "noreply@example.com")',
        ),
        env=(
            ("MAIL_SERVER", "localhost"),
            ("MAIL_PORT", "25"),
            ("MAIL_USE_TLS", "0"),
            ("MAIL_USERNAME", ""),
            ("MAIL_PASSWORD", ""),
            ("MAIL_DEFAULT_SENDER", "noreply@example.com"),
        ),
    ),
    Extension(
        key="cors",
        title="Flask-CORS",
        description="Cross-origin requests for /api/* (CORS_ORIGINS)",
        packages=("Flask-Cors",),
        imports=("from flask_cors import CORS",),
        instances=("cors = CORS()",),
        init=('cors.init_app(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})',),
        settings=('CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")',),
        env=(("CORS_ORIGINS", "*"),),
    ),
    Extension(
        key="jwt",
        title="Flask-JWT-Extended",
        description="JWT token authentication for APIs (jwt)",
        packages=("Flask-JWT-Extended",),
        imports=("from flask_jwt_extended import JWTManager",),
        instances=("jwt = JWTManager()",),
        init=("jwt.init_app(app)",),
        settings=(
            'JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", SECRET_KEY)',
            'JWT_ACCESS_TOKEN_EXPIRES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", "3600"))',
        ),
        env=(("JWT_ACCESS_TOKEN_EXPIRES", "3600"),),
    ),
    Extension(
        key="cache",
        title="Flask-Caching",
        description="Response / function caching (cache)",
        packages=("Flask-Caching",),
        imports=("from flask_caching import Cache",),
        instances=("cache = Cache()",),
        init=("cache.init_app(app)",),
        settings=(
            'CACHE_TYPE = os.getenv("CACHE_TYPE", "SimpleCache")',
            'CACHE_DEFAULT_TIMEOUT = int(os.getenv("CACHE_DEFAULT_TIMEOUT", "300"))',
        ),
        env=(("CACHE_TYPE", "SimpleCache"),),
    ),
    Extension(
        key="limiter",
        title="Flask-Limiter",
        description="Rate limiting (limiter)",
        packages=("Flask-Limiter",),
        imports=(
            "from flask_limiter import Limiter",
            "from flask_limiter.util import get_remote_address",
        ),
        instances=("limiter = Limiter(key_func=get_remote_address)",),
        init=("limiter.init_app(app)",),
        settings=(
            'RATELIMIT_DEFAULT = os.getenv("RATELIMIT_DEFAULT", "200 per day;50 per hour")',
            'RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")',
        ),
        env=(("RATELIMIT_STORAGE_URI", "memory://"),),
    ),
    Extension(
        key="babel",
        title="Flask-Babel",
        description="i18n / l10n (babel)",
        packages=("Flask-Babel",),
        imports=("from flask_babel import Babel",),
        instances=("babel = Babel()",),
        init=("babel.init_app(app)",),
        settings=(
            'BABEL_DEFAULT_LOCALE = os.getenv("BABEL_DEFAULT_LOCALE", "en")',
            'BABEL_DEFAULT_TIMEZONE = "UTC"',
        ),
        env=(("BABEL_DEFAULT_LOCALE", "en"),),
    ),
    Extension(
        key="marshmallow",
        title="Flask-Marshmallow",
        description="Serialization / validation schemas (ma) + marshmallow-sqlalchemy",
        packages=("Flask-Marshmallow", "marshmallow-sqlalchemy"),
        imports=("from flask_marshmallow import Marshmallow",),
        instances=("ma = Marshmallow()",),
        init=("ma.init_app(app)",),
        requires=("sqlalchemy",),
    ),
    Extension(
        key="socketio",
        title="Flask-SocketIO",
        description="WebSockets (socketio). Put handlers in apps/<name>/events.py",
        # simple-websocket 1.3.x uses Python 3.10+ syntax but declares >=3.6: it breaks Flask-SocketIO on 3.9.
        packages=("Flask-SocketIO", 'simple-websocket<1.3; python_version < "3.10"'),
        imports=("from flask_socketio import SocketIO",),
        instances=("socketio = SocketIO()",),
        init=('socketio.init_app(app, cors_allowed_origins=app.config["SOCKETIO_CORS_ORIGINS"])',),
        settings=(
            "# Comma-separated list of allowed origins; empty = same origin only.",
            'SOCKETIO_CORS_ORIGINS = [o.strip() for o in os.getenv("SOCKETIO_CORS_ORIGINS", "").split(",") if o.strip()] or None',
        ),
        env=(("SOCKETIO_CORS_ORIGINS", ""),),
        notes=(
            "manage.py runserver uses socketio.run(). Socket.IO accepts same-origin connections only; "
            "for a frontend on another origin set SOCKETIO_CORS_ORIGINS=http://localhost:5173 in .env "
            "(comma-separated for several)."
        ),
    ),
    Extension(
        key="admin",
        title="Flask-Admin",
        description="Admin panel at /admin, restricted to is_admin users (needs login)",
        packages=("Flask-Admin>=2.0",),
        imports=(
            "from flask_admin import Admin",
            "",
            "from .admin_views import SecureAdminIndexView",
        ),
        instances=('admin = Admin(name="Admin", index_view=SecureAdminIndexView())',),
        init=("admin.init_app(app)",),
        requires=("sqlalchemy", "login"),
        files=(
            ("ext/admin/admin_views.py.tpl", "core/admin_views.py"),
            ("ext/admin/accounts_admin.py.tpl", "apps/accounts/admin.py"),
            ("ext/admin/test_admin.py.tpl", "tests/test_admin.py"),
        ),
        notes=(
            "Create an admin user with `manage.py createsuperuser`, sign in at /accounts/login, "
            "open /admin/. Register models in apps/<name>/admin.py with SecureModelView. "
            "If Flask-Babel is installed in this environment, also run `add babel` "
            "(Flask-Admin uses it automatically and it must be initialised)."
        ),
    ),
    Extension(
        key="debugtoolbar",
        title="Flask-DebugToolbar",
        description="Debug toolbar, active only when DEBUG=True (dev dependency)",
        packages=("Flask-DebugToolbar",),
        imports=(
            "try:",
            "    from flask_debugtoolbar import DebugToolbarExtension",
            "except ImportError:  # dev-only dependency",
            "    DebugToolbarExtension = None",
        ),
        instances=("toolbar = DebugToolbarExtension() if DebugToolbarExtension else None",),
        init=("if toolbar is not None and app.debug:", "    toolbar.init_app(app)"),
        dev=True,
    ),
    Extension(
        key="talisman",
        title="Flask-Talisman",
        description="Security headers + HTTPS redirect (HTTPS forced in production)",
        packages=("Flask-Talisman",),
        imports=("from flask_talisman import Talisman",),
        instances=("talisman = Talisman()",),
        init=(
            "talisman.init_app(",
            "    app,",
            '    force_https=app.config["FORCE_HTTPS"],',
            "    content_security_policy=None,",
            ")",
        ),
        settings=("FORCE_HTTPS = False",),
        prod_settings=('FORCE_HTTPS = os.getenv("FORCE_HTTPS", "1") == "1"',),
        notes="Tune the Content-Security-Policy in core/extensions.py before going live.",
    ),
    Extension(
        key="compress",
        title="Flask-Compress",
        description="gzip / brotli response compression (compress)",
        packages=("Flask-Compress",),
        imports=("from flask_compress import Compress",),
        instances=("compress = Compress()",),
        init=("compress.init_app(app)",),
    ),
]

EXTENSIONS = {e.key: e for e in _ALL}

PRESETS = {
    "minimal": [],
    "web": ["sqlalchemy", "migrate", "login", "wtf"],
    "api": ["sqlalchemy", "migrate", "marshmallow", "cors", "jwt", "limiter"],
    "full": [
        "sqlalchemy", "migrate", "login", "wtf", "mail", "cors", "jwt", "cache",
        "limiter", "babel", "marshmallow", "admin", "compress", "debugtoolbar",
    ],
}

_ALIASES = {
    "sql": "sqlalchemy", "db": "sqlalchemy", "database": "sqlalchemy", "orm": "sqlalchemy",
    "migrations": "migrate", "alembic": "migrate",
    "auth": "login", "csrf": "wtf", "forms": "wtf", "wtforms": "wtf", "email": "mail",
    "jwt-extended": "jwt", "caching": "cache", "ratelimit": "limiter",
    "i18n": "babel", "ma": "marshmallow", "ws": "socketio", "websocket": "socketio",
    "gzip": "compress", "toolbar": "debugtoolbar", "https": "talisman",
}


def resolve_key(name: str) -> str:
    """Map user input ('Flask-SQLAlchemy', 'flask_login', 'db') to a registry key."""
    n = name.strip().lower().replace("_", "-")
    if n.startswith("flask-"):
        n = n[len("flask-"):]
    n = _ALIASES.get(n, n)
    if n in EXTENSIONS:
        return n
    hint = difflib.get_close_matches(n, list(EXTENSIONS) + list(_ALIASES), n=1)
    msg = f"Unknown extension '{name}'."
    if hint:
        msg += f" Did you mean '{hint[0]}'?"
    msg += " Run `flaskforge extensions` to see the list."
    raise KeyError(msg)
