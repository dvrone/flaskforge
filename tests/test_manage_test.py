"""`python manage.py test` - run inside real generated projects (a subprocess, like a user would)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

import flaskforge
from flaskforge.cli import cli

SRC = str(Path(flaskforge.__file__).resolve().parent.parent)


@pytest.fixture()
def project(tmp_path):
    root = tmp_path / "demo"
    result = CliRunner().invoke(cli, ["startproject", "demo", str(root)], catch_exceptions=False)
    assert result.exit_code == 0, result.output
    (root / "tests" / "test_other.py").write_text("def test_other_fails():\n    assert False\n")
    return root


def manage(root, *args, env=None):
    full_env = {**os.environ, "PYTHONPATH": SRC, **(env or {})}
    return subprocess.run(
        [sys.executable, "manage.py", *args],
        cwd=root, capture_output=True, text=True, env=full_env, timeout=120,
    )


def output(result):
    return result.stdout + result.stderr


def test_test_command_is_listed_in_help(project):
    result = manage(project, "--help")
    assert result.returncode == 0 and "\n  test " in output(result)


def test_runs_whole_suite_and_propagates_failure(project):
    result = manage(project, "test")
    assert result.returncode == 1  # test_other fails
    assert "1 failed" in output(result) and "passed" in output(result)


def test_label_selects_one_test_module(project):
    ok = manage(project, "test", "main")
    assert ok.returncode == 0, output(ok)
    assert "test_other" not in output(ok)

    failing = manage(project, "test", "other")
    assert failing.returncode == 1 and "1 failed" in output(failing)


def test_several_labels_and_path_node_ids(project):
    both = manage(project, "test", "main", "tests/test_main.py::test_health", "-v")
    assert both.returncode == 0, output(both)
    assert "test_health PASSED" in output(both)


def test_extra_arguments_are_passed_to_pytest(project):
    result = manage(project, "test", "main", "-k", "health")
    assert result.returncode == 0, output(result)
    assert "1 passed" in output(result) and "deselected" in output(result)


def test_unknown_label_is_a_clear_error(project):
    result = manage(project, "test", "nonexistent")
    assert result.returncode != 0
    assert "Unknown test label 'nonexistent'" in output(result)


def test_app_label_from_startapp(project):
    subprocess.run(
        [sys.executable, "manage.py", "startapp", "notes"],
        cwd=project, check=True, capture_output=True, env={**os.environ, "PYTHONPATH": SRC},
    )
    result = manage(project, "test", "notes")
    assert result.returncode == 0, output(result)
    assert "test_notes_index PASSED" in output(manage(project, "test", "notes", "-v"))


def test_always_runs_with_testing_environment(project):
    (project / "tests" / "test_env.py").write_text(
        "import os\n\n\ndef test_app_env():\n    assert os.environ['APP_ENV'] == 'testing'\n"
    )
    # even when the shell (or .env) says otherwise
    result = manage(project, "test", "env", env={"APP_ENV": "production"})
    assert result.returncode == 0, output(result)
