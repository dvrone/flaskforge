<p align="center">
  <img src="https://raw.githubusercontent.com/dvrone/flaskforge/main/logo.png" alt="flaskforge logo" width="400">
</p>

<p align="center"><b>CLI для Flask в духе Django.</b></p>

<p align="center">
  <a href="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml"><img src="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://pypi.org/project/flaskforge-cli/"><img src="https://img.shields.io/pypi/v/flaskforge-cli" alt="PyPI version"></a>
</p>

<p align="center"><a href="https://github.com/dvrone/flaskforge/blob/main/README.md">English</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.zh.md">简体中文</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.ja.md">日本語</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.de.md">Deutsch</a> | <b>Русский</b></p>

flaskforge создаёт каркас большого, хорошо структурированного проекта на Flask
(фабрика приложения, настройки для каждого окружения, `INSTALLED_APPS` как в Django, тесты, Docker)
и подключает расширения Flask одной командой.

```bash
pipx install flaskforge-cli          # или: pip install flaskforge-cli
flaskforge startproject shop --preset web
cd shop
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py makemigrations -m "initial" && python manage.py migrate
python manage.py createsuperuser
python manage.py runserver           # http://127.0.0.1:8000
```

Пакет на PyPI называется **`flaskforge-cli`**; команда и Python-пакет называются `flaskforge`.
Требуется Python 3.9 или новее.

Узнать версию установленного CLI можно командой `flaskforge --version`.

## Команды

### Глобальные: `flaskforge ...`

| Команда | Что делает |
| --- | --- |
| `startproject NAME [DIR] [--preset P] [-e EXT,...] [--install] [--force] [--dry-run]` | Создаёт проект. Пресеты: `minimal` (по умолчанию), `web`, `api`, `full`. Ключи `-e` и `--with` добавляют расширения к выбранному пресету. |
| `startapp NAME [--api] [--force]` | Создаёт приложение в `apps/` и регистрирует его в `INSTALLED_APPS`. `--force` может перезаписать сгенерированные файлы вне каталога нового приложения, например `tests/test_NAME.py`, но не может заменить существующий каталог приложения. |
| `add EXT... [--no-install] [--force]` | Устанавливает расширения через `pip install` и подключает их к проекту. Имена разделяются пробелами, например `flaskforge add sqlalchemy login`. |
| `extensions` | Показывает поддерживаемые расширения и пресеты. Галочка означает, что расширение настроено в текущем проекте, а не то, что его Python-пакеты установлены. |

`startapp`, `add` и `extensions` работают из любого подкаталога проекта.

`flaskforge startproject --install` устанавливает зависимости из сгенерированного `requirements-dev.txt` в то окружение Python, в котором запущен FlaskForge. Если вы установили FlaskForge через pipx, следуйте инструкции выше, чтобы установить зависимости в виртуальное окружение проекта.

`flaskforge add --no-install` пропускает `pip install`, но всё равно настраивает расширения и обновляет файлы requirements проекта. Это не пробный запуск (dry run).

### Пресеты

| Пресет | Расширения |
| --- | --- |
| `minimal` | нет |
| `web` | `sqlalchemy`, `migrate`, `login`, `wtf` |
| `api` | `sqlalchemy`, `migrate`, `marshmallow`, `cors`, `jwt`, `limiter` |
| `full` | `sqlalchemy`, `migrate`, `login`, `wtf`, `mail`, `cors`, `jwt`, `cache`, `limiter`, `babel`, `marshmallow`, `admin`, `compress`, `debugtoolbar` |

Ключи `-e`/`--with` добавляют расширения к пресету: `-e socketio,talisman` или `-e socketio -e talisman`. `socketio` и `talisman` не входят ни в один пресет, поэтому добавляйте их через `-e` или `flaskforge add`.

### Команды проекта: `python manage.py ...`

Помимо перечисленных ниже команд, здесь также работают `startapp`, `add` и `extensions`. Для создания проекта используйте `flaskforge startproject`.

| Команда | Что делает |
| --- | --- |
| `runserver [-h HOST] [-p PORT] [--debug/--no-debug] [--reload/--no-reload]` | Запускает сервер разработки (по умолчанию на `127.0.0.1:8000`). Режим отладки по умолчанию берётся из конфигурации приложения, а автоперезагрузка следует итоговой настройке отладки. |
| `makemigrations [-m MSG]` | Создаёт миграции. `init` выполняется перед генерацией только при отсутствии каталога `migrations/`. |
| `migrate [--revision REV]` | Применяет миграции до `REV` (по умолчанию `head`) |
| `rollback [--revision REV]` | Откатывает миграции до `REV` (по умолчанию `-1`, на одну ревизию назад) |
| `createsuperuser` | Создаёт администратора (если установлен `login`) |
| `test [LABEL...] [pytest args]` | Запускает тесты с `APP_ENV=testing` (см. ниже) |
| `check` | Загружает приложение и считает blueprints и маршруты без встроенного эндпоинта `static`. Список маршрутов показывает `routes`. |
| `shell`, `routes`, `run` | Встроенные команды Flask |

Для `makemigrations`, `migrate` и `rollback` нужно расширение `migrate`. В проект с пресетом `minimal` по умолчанию его можно добавить командой `python manage.py add migrate`.

#### Запуск тестов

`manage.py test` требует pytest. Если он не установлен, выполните в окружении проекта `python -m pip install -r requirements-dev.txt`.

```bash
python manage.py test                       # все тесты
python manage.py test products              # tests/test_products.py (имя приложения или темы)
python manage.py test products accounts     # несколько меток
python manage.py test products -x -k create # всё после меток передаётся в pytest
python manage.py test tests/test_main.py::test_health   # пути и node id тоже работают
```

Относительные пути к тестам отсчитываются от каталога, где лежит `manage.py`.
Метки указываются первыми. Метка `x` передаёт в pytest все подходящие пути: `tests/test_x.py`, `tests/x/`, `apps/x/tests/` и `apps/x/tests.py`. На неизвестную метку выдаётся ошибка: команда не завершается молча, ничего не запустив.
Тесты всегда выполняются с `APP_ENV=testing` (SQLite в памяти, CSRF и ограничения частоты запросов отключены), что бы ни было задано в оболочке или `.env`, поэтому база данных разработки не затрагивается. Код возврата совпадает с кодом pytest, что удобно для CI.

### Инициализация в существующем каталоге (например, в только что склонированном репозитории)

```bash
git clone git@github.com:you/flask-notes-app.git && cd flask-notes-app
flaskforge startproject flask_notes . --preset web --dry-run  # сначала предпросмотр
flaskforge startproject flask_notes . --preset web            # затем применить
```

Если имя текущей папки уже является допустимым именем проекта, `flaskforge startproject .` использует его и создаёт каркас прямо на месте. Имя проекта должно начинаться с ASCII-буквы и может содержать только ASCII-буквы, цифры, дефисы и подчёркивания.

`startproject` работает и в непустом каталоге. По умолчанию существующие файлы не перезаписываются:

| Существующий файл | Что происходит |
| --- | --- |
| `README.md`, `AGENTS.md` | остаётся без изменений |
| `.gitignore` | недостающие записи дописываются в конец, ваши строки остаются первыми |
| `.env`, `.env.example` | недостающие пары `KEY=value` дописываются, ваши значения сохраняются |
| `.git/`, `LICENSE` и любые файлы, которые flaskforge не генерирует | не затрагиваются |
| любой другой файл, который генерирует flaskforge (`manage.py`, `config/settings.py`, ...) | **конфликт** |

Все конфликты выявляются до начала записи. Если они есть, команда выводит их список и завершается, не изменив ни одного файла. Уберите эти файлы или передайте `--force`, чтобы перезаписать их (`README.md`, `AGENTS.md`, `.gitignore` и файлы `.env` всё равно сохраняются, а каталоги никогда не заменяются). `--dry-run` показывает результат без записи на диск. Предпросмотр может завершиться успешно, даже если сообщает о конфликтах, поэтому проверьте вывод перед применением.
Даже вместе с `--install` ключ `--dry-run` не устанавливает зависимости.

## Структура проекта

```
config/settings.py   конфигурации Base / Development / Testing / Production, INSTALLED_APPS
core/__init__.py     фабрика create_app(); загружает все приложения из INSTALLED_APPS
core/extensions.py   экземпляры расширений (db, login_manager, ...), заполняется командой `add`
apps/<name>/         views.py (bp), models.py; тесты в tests/
templates/ static/   общие шаблоны (base.html) и статика
tests/               pytest с фикстурами app/client
wsgi.py Dockerfile .env AGENTS.md
```

`AGENTS.md` объясняет ИИ-агентам для программирования (Claude Code, Codex, Cursor, ...), как устроен проект: использовать команды `manage.py` вместо ручного подключения, сохранять маркеры `# forge:`, запускать `manage.py test` и не ослаблять настройки безопасности по умолчанию. Сам flaskforge описан для LLM в [`llms.txt`](https://raw.githubusercontent.com/dvrone/flaskforge/main/llms.txt).

Называйте приложения в нижнем регистре в стиле snake_case, например `user_profiles`; дефисы не допускаются.

`startapp products` создаёт HTML-страницу по адресу `/products/` и шаблон в `apps/products/templates/products/`. С `startapp products --api` начальный маршрут возвращает JSON по адресу `/api/products/`, а HTML-шаблон не создаётся.

Каждое приложение из `INSTALLED_APPS` загружается автоматически:

| Файл | Назначение |
| --- | --- |
| `models.py` | Импортируется, чтобы ORM и миграции видели ваши модели |
| `events.py` | Импортируется (например, обработчики Flask-SocketIO) |
| `admin.py` | Импортируется (представления моделей Flask-Admin, аналог `admin.py` в Django) |
| `views.py` | Объявите `bp` или непустой список `blueprints`. Если заданы оба, приоритет у непустого списка. |
| `commands.py` | `commands = [...]` добавляются в CLI |

Приложения называются во множественном числе, а классы в единственном: `startapp products` создаёт `apps/products/` (URL `/products/`, шаблоны в `products/`) с `Product`, `ProductForm` и `ProductSchema`. В имени в стиле snake_case в единственное число переводится только последнее слово (`blog_categories` -> `BlogCategory`); неправильные формы множественного числа (`people` -> `Person`) и неисчисляемые слова (`news` -> `News`) тоже обрабатываются.

Blueprints, подключённые под `/api`, освобождены от CSRF-проверки (JSON API с аутентификацией по токену).

## Поддерживаемые расширения

| Ключ | Пакет | Примечания |
| --- | --- | --- |
| `sqlalchemy` | Flask-SQLAlchemy | `db`, `TimestampMixin` в `core/mixins.py` |
| `migrate` | Flask-Migrate | Требует `sqlalchemy` |
| `login` | Flask-Login | Создаёт `apps/accounts` (User, регистрация, вход, выход, `createsuperuser`) |
| `admin` | Flask-Admin | Панель по адресу `/admin`, **доступна только пользователям с `is_admin`**; требует `login` |
| `wtf` | Flask-WTF | Формы и глобальная защита от CSRF |
| `mail` | Flask-Mail | |
| `cors` | Flask-CORS | Применяется к `/api/*` |
| `jwt` | Flask-JWT-Extended | |
| `cache` | Flask-Caching | |
| `limiter` | Flask-Limiter | |
| `babel` | Flask-Babel | |
| `marshmallow` | Flask-Marshmallow | Требует `sqlalchemy` |
| `socketio` | Flask-SocketIO | `runserver` автоматически использует `socketio.run()`. По умолчанию разрешены только подключения с того же origin; для фронтенда на другом origin задайте `SOCKETIO_CORS_ORIGINS` (через запятую) в `.env`. Обработчики размещаются в `apps/<name>/events.py` |
| `debugtoolbar` | Flask-DebugToolbar | Зависимость для разработки, активна только при `DEBUG=True` |
| `talisman` | Flask-Talisman | Принудительный HTTPS в продакшене |
| `compress` | Flask-Compress | |

Зависимости разрешаются автоматически (`add admin` добавляет также `login` и `sqlalchemy`).
Чтобы добавить новое расширение, допишите одну запись `Extension(...)` в `src/flaskforge/registry.py`.

### Панель администратора

В новом проекте перед созданием администратора создайте и примените первую миграцию базы данных:

```bash
python manage.py add admin migrate
python manage.py makemigrations -m "accounts"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
# войдите на /accounts/login, затем откройте /admin/
```

Если миграция accounts уже применена, пропустите `makemigrations` и `migrate`.

Регистрируйте модели своих приложений в `apps/<name>/admin.py` (`startapp` создаёт этот файл автоматически, если установлен `admin`). Всегда используйте `SecureModelView` из `core/admin_views.py`: у обычного представления Flask-Admin нет контроля доступа. Анонимные посетители перенаправляются на страницу входа, а вошедшие пользователи без прав администратора получают `403`.

Если в вашем окружении установлен Flask-Babel, выполните также `add babel`: Flask-Admin использует его автоматически, поэтому его необходимо инициализировать.

## Как это работает

`add` вставляет код над комментариями-маркерами `# forge:...` в `core/extensions.py` и `config/settings.py`, поэтому не удаляйте эти комментарии. Операции идемпотентны (повторный запуск той же команды ничего не меняет), а существующие файлы никогда не перезаписываются без `--force`.
Метаданные проекта хранятся в `.flaskforge.json`. Расширения, уже записанные там, `add --force` не переустанавливает и не настраивает заново.

## Разработка

```bash
git clone https://github.com/dvrone/flaskforge.git && cd flaskforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

CI запускает тесты на Python 3.9-3.13, собирает и устанавливает пакет в чистом окружении, а затем создаёт проект с пресетом `full` и прогоняет его тесты. Workflow запускается при push в `main` и для pull request.

### Выпуск релиза

```bash
# повысьте версию в pyproject.toml и src/flaskforge/__init__.py, затем:
rm -rf dist && python -m build && twine upload dist/*
git commit -am "Release X.Y.Z" && git tag vX.Y.Z && git push origin main --tags
```

## Лицензия

См. [LICENSE](https://github.com/dvrone/flaskforge/blob/main/LICENSE).
