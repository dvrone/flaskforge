# [[ project ]]

A Flask project generated with [flaskforge](https://pypi.org/project/flaskforge-cli/).

## Getting started

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
# .env was generated with a random SECRET_KEY (never commit it)
python manage.py runserver        # http://127.0.0.1:8000
```

If the project has Flask-Migrate enabled (the `migrate` extension), create and apply the initial migration:

```bash
python manage.py makemigrations -m "initial"
python manage.py migrate
```

## Layout

```
config/settings.py   settings (Base / Development / Testing / Production), INSTALLED_APPS
core/__init__.py     create_app() - the application factory
core/extensions.py   Flask extension instances (db, login_manager, ...)
apps/<name>/         one package per app: views.py (bp), models.py, templates/<name>/
templates/           shared templates (base.html)
tests/               pytest
```

## Commands

```bash
python manage.py startapp blog            # new app in apps/blog
python manage.py startapp posts --api     # JSON API app at /api/posts
python manage.py add sqlalchemy migrate   # install and wire up extensions
python manage.py extensions               # list available extensions
python manage.py makemigrations -m "msg"  # create a migration
python manage.py migrate                  # apply migrations
python manage.py routes                   # list URL rules
python manage.py shell
python manage.py test                     # run the tests (APP_ENV=testing)
python manage.py test main -x             # starter tests in tests/test_main.py; stop at first failure
```

Do not remove the `# forge:...` comments in `config/settings.py` and `core/extensions.py`:
flaskforge uses them to know where to insert code.

## Deployment

Before building the Docker image, add `.env` to `.dockerignore` in the project root
so local secrets are not copied into the image. Pass production secrets as environment
variables when starting the container.

```bash
APP_ENV=production SECRET_KEY=... gunicorn wsgi:app
# or: docker build -t [[ project_slug ]] . && docker run -e SECRET_KEY=... -p 8000:8000 [[ project_slug ]]
```
