<p align="center">
  <img src="https://raw.githubusercontent.com/dvrone/flaskforge/main/logo.png" alt="flaskforge logo" width="400">
</p>

<p align="center"><b>为 Flask 打造的类 Django 命令行工具。</b></p>

<p align="center">
  <a href="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml"><img src="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://pypi.org/project/flaskforge-cli/"><img src="https://img.shields.io/pypi/v/flaskforge-cli" alt="PyPI version"></a>
</p>

<p align="center"><a href="https://github.com/dvrone/flaskforge/blob/main/README.md">English</a> | <b>简体中文</b> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.ja.md">日本語</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.de.md">Deutsch</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.ru.md">Русский</a></p>

flaskforge 可以生成一个结构清晰、适合大型应用的 Flask 项目
（应用工厂、按环境划分的配置、Django 风格的 `INSTALLED_APPS`、测试、Docker），
并且只需一条命令即可接入各种 Flask 扩展。

```bash
pipx install flaskforge-cli          # 或者：pip install flaskforge-cli
flaskforge startproject shop --preset web
cd shop
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py makemigrations -m "initial" && python manage.py migrate
python manage.py createsuperuser
python manage.py runserver           # http://127.0.0.1:8000
```

PyPI 上的包名是 **`flaskforge-cli`**；命令名和 Python 包名是 `flaskforge`。
需要 Python 3.9 或更高版本。

运行 `flaskforge --version` 可查看已安装的 CLI 版本。

## 命令

### 全局命令：`flaskforge ...`

| 命令 | 作用 |
| --- | --- |
| `startproject NAME [DIR] [--preset P] [-e EXT,...] [--install] [--force] [--dry-run]` | 创建项目。预设：`minimal`（默认）、`web`、`api`、`full`。使用 `-e` 或 `--with` 可在所选预设上追加扩展。 |
| `startapp NAME [--api] [--force]` | 在 `apps/` 下创建应用并注册到 `INSTALLED_APPS`。`--force` 可以覆盖新应用目录之外的生成文件（例如 `tests/test_NAME.py`），但不能替换已存在的应用目录。 |
| `add EXT... [--no-install] [--force]` | 用 `pip install` 安装扩展并接入项目。多个名称用空格分隔，例如 `flaskforge add sqlalchemy login`。 |
| `extensions` | 列出支持的扩展和预设。对勾表示该扩展已在当前项目中配置，并不代表其 Python 包已安装。 |

`startapp`、`add` 和 `extensions` 可以在项目的任意子目录中运行。

`flaskforge startproject --install` 会根据生成的 `requirements-dev.txt`，将依赖安装到运行 FlaskForge 的 Python 环境中。如果你是用 pipx 安装的 FlaskForge，请按照上面的步骤把依赖安装到项目自己的虚拟环境中。

`flaskforge add --no-install` 会跳过 `pip install`，但仍会配置扩展并更新项目的 requirements 文件。它并不是试运行（dry run）。

### 预设

| 预设 | 包含的扩展 |
| --- | --- |
| `minimal` | 无 |
| `web` | `sqlalchemy`、`migrate`、`login`、`wtf` |
| `api` | `sqlalchemy`、`migrate`、`marshmallow`、`cors`、`jwt`、`limiter` |
| `full` | `sqlalchemy`、`migrate`、`login`、`wtf`、`mail`、`cors`、`jwt`、`cache`、`limiter`、`babel`、`marshmallow`、`admin`、`compress`、`debugtoolbar` |

使用 `-e`/`--with` 为预设追加扩展，写法可以是 `-e socketio,talisman`，也可以是 `-e socketio -e talisman`。`socketio` 和 `talisman` 不在任何预设中，需要通过 `-e` 或 `flaskforge add` 添加。

### 项目级命令：`python manage.py ...`

除下列命令外，`startapp`、`add` 和 `extensions` 在这里同样可用。创建项目请使用 `flaskforge startproject`。

| 命令 | 作用 |
| --- | --- |
| `runserver [-h HOST] [-p PORT] [--debug/--no-debug] [--reload/--no-reload]` | 启动开发服务器（默认监听 `127.0.0.1:8000`）。调试模式默认取自应用配置；自动重载默认跟随最终的调试设置。 |
| `makemigrations [-m MSG]` | 创建迁移。仅当 `migrations/` 目录不存在时，才会在生成迁移前先执行 `init`。 |
| `migrate [--revision REV]` | 将迁移应用到 `REV`（默认：`head`） |
| `rollback [--revision REV]` | 将迁移回退到 `REV`（默认：`-1`，即回退一个版本） |
| `createsuperuser` | 创建管理员用户（需已安装 `login`） |
| `test [LABEL...] [pytest args]` | 以 `APP_ENV=testing` 运行测试（见下文） |
| `check` | 加载应用并统计蓝图和路由数量，不包括内置的 `static` 端点。使用 `routes` 可逐条列出路由。 |
| `shell`、`routes`、`run` | Flask 内置命令 |

`makemigrations`、`migrate` 和 `rollback` 需要 `migrate` 扩展。默认的 `minimal` 项目可通过 `python manage.py add migrate` 添加。

#### 运行测试

`manage.py test` 依赖 pytest。如果尚未安装，请在项目环境中运行 `python -m pip install -r requirements-dev.txt`。

```bash
python manage.py test                       # 整个测试套件
python manage.py test products              # tests/test_products.py（应用名或主题名）
python manage.py test products accounts     # 多个标签
python manage.py test products -x -k create # 标签之后的内容会传给 pytest
python manage.py test tests/test_main.py::test_health   # 也支持路径和节点 ID
```

相对测试路径以 `manage.py` 所在目录为基准解析。
标签必须写在前面。标签 `x` 会把所有匹配的路径传给 pytest：`tests/test_x.py`、`tests/x/`、`apps/x/tests/` 和 `apps/x/tests.py`。未知标签会报错，而不是悄无声息地什么都不运行。
无论你的 shell 或 `.env` 如何设置，测试始终以 `APP_ENV=testing` 运行（内存 SQLite，关闭 CSRF 和速率限制），因此绝不会触碰开发数据库。退出码即 pytest 的退出码，便于在 CI 中使用。

### 在已有目录中初始化（例如刚克隆的 git 仓库）

```bash
git clone git@github.com:you/flask-notes-app.git && cd flask-notes-app
flaskforge startproject flask_notes . --preset web --dry-run  # 先预览
flaskforge startproject flask_notes . --preset web            # 确认后再应用
```

如果当前文件夹名本身就是合法的项目名，`flaskforge startproject .` 会使用该名称并原地生成项目。项目名必须以 ASCII 字母开头，且只能包含 ASCII 字母、数字、连字符和下划线。

`startproject` 可以在非空目录中使用。默认情况下，它不会覆盖已有文件：

| 已有文件 | 处理方式 |
| --- | --- |
| `README.md`、`AGENTS.md` | 原样保留 |
| `.gitignore` | 追加缺失的条目，你原有的行排在前面 |
| `.env`、`.env.example` | 追加缺失的 `KEY=value` 键值对，保留你原有的值 |
| `.git/`、`LICENSE` 以及任何 flaskforge 不会生成的文件 | 不做改动 |
| flaskforge 会生成的其他文件（`manage.py`、`config/settings.py` 等） | **冲突** |

所有冲突都会在写入任何内容之前检测出来。如果存在冲突，命令会列出它们并退出，不修改任何文件。你可以移走这些文件，或使用 `--force` 覆盖（`README.md`、`AGENTS.md`、`.gitignore` 和 `.env` 文件仍会保留，目录永远不会被替换）。使用 `--dry-run` 可以在不写入任何内容的情况下预览结果。即使报告了冲突，预览也可能以成功状态退出，因此应用前请检查其输出。
即使指定了 `--install`，`--dry-run` 也不会安装依赖。

## 生成的目录结构

```
config/settings.py   Base / Development / Testing / Production 配置、INSTALLED_APPS
core/__init__.py     create_app() 工厂函数；加载 INSTALLED_APPS 中的所有应用
core/extensions.py   扩展实例（db、login_manager 等），由 `add` 填充
apps/<name>/         views.py (bp)、models.py；测试位于 tests/
templates/ static/   公共模板（base.html）和静态资源
tests/               pytest，含 app/client fixtures
wsgi.py Dockerfile .env AGENTS.md
```

`AGENTS.md` 向 AI 编程代理（Claude Code、Codex、Cursor 等）说明项目的工作方式：使用 `manage.py` 命令而不是手动接线、保留 `# forge:` 标记、运行 `manage.py test`，并保持安全默认设置。flaskforge 本身面向 LLM 的说明见 [`llms.txt`](https://raw.githubusercontent.com/dvrone/flaskforge/main/llms.txt)。

应用名请使用小写 snake_case，例如 `user_profiles`；不允许使用连字符。

`startapp products` 会在 `/products/` 创建一个 HTML 页面，并在 `apps/products/templates/products/` 中创建模板。使用 `startapp products --api` 时，初始路由在 `/api/products/` 返回 JSON，且不生成 HTML 模板。

`INSTALLED_APPS` 中的每个应用都会自动加载：

| 文件 | 用途 |
| --- | --- |
| `models.py` | 导入后 ORM 和迁移工具才能识别你的模型 |
| `events.py` | 会被导入（例如 Flask-SocketIO 事件处理器） |
| `admin.py` | 会被导入（Flask-Admin 模型视图，类似 Django 的 `admin.py`） |
| `views.py` | 定义 `bp` 或非空的 `blueprints` 列表。如果两者都定义了，非空列表优先。 |
| `commands.py` | `commands = [...]` 中的命令会添加到 CLI |

应用名用复数，类名用单数：`startapp products` 会创建 `apps/products/`（URL 为 `/products/`，模板位于 `products/`），其中包含 `Product`、`ProductForm` 和 `ProductSchema`。snake_case 名称只将最后一个单词单数化（`blog_categories` -> `BlogCategory`）；不规则复数（`people` -> `Person`）和不可数名词（`news` -> `News`）也能正确处理。

挂载在 `/api` 下的蓝图免除 CSRF 校验（基于令牌认证的 JSON API）。

## 支持的扩展

| 键名 | 包 | 说明 |
| --- | --- | --- |
| `sqlalchemy` | Flask-SQLAlchemy | 提供 `db`，以及 `core/mixins.py` 中的 `TimestampMixin` |
| `migrate` | Flask-Migrate | 依赖 `sqlalchemy` |
| `login` | Flask-Login | 生成 `apps/accounts`（User、注册、登录、登出、`createsuperuser`） |
| `admin` | Flask-Admin | 管理面板位于 `/admin`，**仅限 `is_admin` 用户访问**；依赖 `login` |
| `wtf` | Flask-WTF | 表单和全局 CSRF 保护 |
| `mail` | Flask-Mail | |
| `cors` | Flask-CORS | 应用于 `/api/*` |
| `jwt` | Flask-JWT-Extended | |
| `cache` | Flask-Caching | |
| `limiter` | Flask-Limiter | |
| `babel` | Flask-Babel | |
| `marshmallow` | Flask-Marshmallow | 依赖 `sqlalchemy` |
| `socketio` | Flask-SocketIO | `runserver` 会自动使用 `socketio.run()`。默认只允许同源连接；如果前端位于其他源，请在 `.env` 中设置 `SOCKETIO_CORS_ORIGINS`（逗号分隔）。事件处理器写在 `apps/<name>/events.py` |
| `debugtoolbar` | Flask-DebugToolbar | 开发依赖，仅在 `DEBUG=True` 时启用 |
| `talisman` | Flask-Talisman | 生产环境中强制使用 HTTPS |
| `compress` | Flask-Compress | |

依赖会自动解析（`add admin` 会同时添加 `login` 和 `sqlalchemy`）。
要增加新的扩展，只需在 `src/flaskforge/registry.py` 中追加一个 `Extension(...)` 条目。

### 管理面板

在全新项目中，创建管理员之前请先创建并应用初始数据库迁移：

```bash
python manage.py add admin migrate
python manage.py makemigrations -m "accounts"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
# 在 /accounts/login 登录，然后打开 /admin/
```

如果 accounts 迁移已经应用过，请跳过 `makemigrations` 和 `migrate`。

在 `apps/<name>/admin.py` 中注册你自己应用的模型（安装了 `admin` 时，`startapp` 会自动生成该文件）。务必使用 `core/admin_views.py` 中的 `SecureModelView`：原生的 Flask-Admin 视图没有任何访问控制。匿名访问者会被重定向到登录页，已登录的非管理员用户会收到 `403`。

如果你的环境中安装了 Flask-Babel，请同时运行 `add babel`：Flask-Admin 会自动使用它，因此必须对其进行初始化。

## 工作原理

`add` 会在 `core/extensions.py` 和 `config/settings.py` 中的 `# forge:...` 标记注释上方插入代码，请保留这些注释。所有操作都是幂等的（同一命令运行两次不会产生任何变化），并且不使用 `--force` 时绝不覆盖已有文件。
项目元数据保存在 `.flaskforge.json` 中。对于其中已记录的扩展，`add --force` 不会重新安装或重新配置。

## 开发

```bash
git clone https://github.com/dvrone/flaskforge.git && cd flaskforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

CI 会在 Python 3.9-3.13 上运行测试套件，在干净环境中构建并安装该包，然后用 full 预设生成一个项目并运行其自带测试。工作流在推送到 `main` 以及提交拉取请求时运行。

### 发布

```bash
# 先在 pyproject.toml 和 src/flaskforge/__init__.py 中升级版本号，然后：
rm -rf dist && python -m build && twine upload dist/*
git commit -am "Release X.Y.Z" && git tag vX.Y.Z && git push origin main --tags
```

## 许可证

参见 [LICENSE](https://github.com/dvrone/flaskforge/blob/main/LICENSE)。
