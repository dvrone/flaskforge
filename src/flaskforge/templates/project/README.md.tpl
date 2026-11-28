# [[ project ]]

Flask loyihasi (`flaskforge` bilan yaratilgan).

## Ishga tushirish

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pip install flaskforge          # manage.py uchun
python manage.py runserver
```

## Tuzilma

```
config/settings.py   # sozlamalar (Base/Development/Testing/Production), INSTALLED_APPS
core/__init__.py     # create_app() - application factory
core/extensions.py   # barcha Flask extension obyektlari (db, login_manager, ...)
apps/<name>/         # har bir app: views.py (bp), models.py, templates/<name>/
templates/           # umumiy shablonlar (base.html)
tests/               # pytest
```

## Buyruqlar

```bash
python manage.py startapp blog            # yangi app (apps/blog)
python manage.py startapp posts --api     # JSON API app (/api/posts)
python manage.py add sqlalchemy migrate   # extension qo'shish
python manage.py extensions               # mavjud extensionlar
python manage.py makemigrations -m "msg"  # migratsiya yaratish
python manage.py migrate                  # migratsiyani qo'llash
python manage.py routes                   # URL'lar ro'yxati
python manage.py shell
pytest
```

`config/settings.py` va `core/extensions.py` ichidagi `# forge:...` izohlarini o'chirmang:
flaskforge kodni aynan shu joylarga qo'shadi.
