# flaskforge

Flask uchun Django'ga o'xshash CLI: katta loyiha strukturasini avtomatik yaratadi va
Flask extensionlarini bitta buyruq bilan ulaydi.

## O'rnatish

```bash
pip install -e .
```

## Ishlatish

```bash
flaskforge startproject shop --preset web      # minimal | web | api | full
cd shop
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt && pip install -e /path/to/flaskforge

python manage.py startapp blog                 # apps/blog (HTML blueprint)
python manage.py startapp posts --api          # apps/posts (JSON API, /api/posts)
python manage.py add mail cache limiter        # extension qo'shish (pip install + kod ulash)
python manage.py makemigrations -m "initial"   # Flask-Migrate (init avtomatik)
python manage.py migrate
python manage.py createsuperuser               # `add login` dan keyin
python manage.py runserver                     # http://127.0.0.1:8000
python manage.py extensions                    # ro'yxat
```

`flaskforge startapp|add|extensions` loyihaning istalgan papkasidan ham ishlaydi.

## Yaratiladigan struktura

```
config/settings.py   Base/Development/Testing/Production, INSTALLED_APPS
core/__init__.py     create_app() - app factory, INSTALLED_APPS ni avtomatik yuklaydi
core/extensions.py   db, login_manager, ... (marker'lar orqali avtomatik to'ldiriladi)
apps/<name>/         views.py (bp), models.py, [forms.py, schemas.py, events.py, commands.py]
templates/ static/ tests/ wsgi.py Dockerfile .env
```

Har bir app'dan avtomatik yuklanadi: `models.py`, `events.py`, `views.py` (`bp`),
`commands.py` (`commands = [...]` -> `manage.py` buyruqlari).

## Qo'llab-quvvatlanadigan extensionlar

sqlalchemy, migrate, login (apps/accounts bilan), wtf (CSRF), mail, cors, jwt, cache,
limiter, babel, marshmallow, socketio, admin, debugtoolbar, talisman, compress.

Yangisini qo'shish: `src/flaskforge/registry.py` ichiga bitta `Extension(...)` yozuvi.

## Qanday ishlaydi

`add` buyrug'i `core/extensions.py` va `config/settings.py` ichidagi `# forge:...`
izohlari (marker) tepasiga kod qo'shadi. Amal idempotent: ikki marta ishlatsangiz
hech narsa takrorlanmaydi. Mavjud fayllar `--force`siz ustidan yozilmaydi.

## Test

```bash
pip install -e ".[dev]" && pytest
```
