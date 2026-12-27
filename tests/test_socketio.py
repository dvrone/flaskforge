"""Socket.IO wiring: CORS defaults/parsing and handlers surviving several create_app() calls."""
import os
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

import flaskforge
from flaskforge.cli import cli

pytest.importorskip("flask_socketio")
SRC = str(Path(flaskforge.__file__).resolve().parent.parent)


@pytest.fixture()
def project(tmp_path):
    root = tmp_path / "demo"
    result = CliRunner().invoke(
        cli, ["startproject", "demo", str(root), "-e", "socketio"], catch_exceptions=False
    )
    assert result.exit_code == 0, result.output
    return root


def run_py(root, code, **env):
    full = {k: v for k, v in os.environ.items() if k != "SOCKETIO_CORS_ORIGINS"}
    full.update(PYTHONPATH=SRC, **env)
    return subprocess.run([sys.executable, "-c", code], cwd=root, env=full,
                          capture_output=True, text=True, timeout=120)


CORS = "from config import get_config; print(repr(get_config('testing').SOCKETIO_CORS_ORIGINS))"


def test_cors_defaults_to_same_origin_only(project):
    assert (project / ".env").read_text().count("SOCKETIO_CORS_ORIGINS=\n") == 1
    result = run_py(project, CORS)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "None"


def test_cors_origins_are_a_comma_separated_list(project):
    result = run_py(project, CORS, SOCKETIO_CORS_ORIGINS="http://a.test, http://b.test ,")
    assert result.stdout.strip() == "['http://a.test', 'http://b.test']"


def test_handlers_work_on_every_app_instance(project):
    (project / "apps" / "chat").mkdir()
    (project / "apps" / "chat" / "__init__.py").write_text("")
    (project / "apps" / "chat" / "events.py").write_text(
        "from core.extensions import socketio\n\n\n"
        "@socketio.on('ping')\n"
        "def on_ping():\n"
        "    socketio.emit('pong', {'ok': True})\n"
    )
    settings = project / "config" / "settings.py"
    settings.write_text(settings.read_text().replace("# forge:apps", '"apps.chat",\n        # forge:apps'))
    code = (
        "from core import create_app, extensions\n"
        "for _ in range(2):\n"
        "    app = create_app('testing')\n"
        "    client = extensions.socketio.test_client(app)\n"
        "    client.emit('ping')\n"
        "    names = [m['name'] for m in client.get_received()]\n"
        "    assert 'pong' in names, names\n"
        "print('ok')\n"
    )
    result = run_py(project, code)
    assert result.returncode == 0, result.stdout + result.stderr
    assert result.stdout.strip().endswith("ok")
