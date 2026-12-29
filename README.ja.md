<p align="center">
  <img src="https://raw.githubusercontent.com/dvrone/flaskforge/main/logo.png" alt="flaskforge logo" width="400">
</p>

<p align="center"><b>Flask のための Django ライクな CLI。</b></p>

<p align="center">
  <a href="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml"><img src="https://github.com/dvrone/flaskforge/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="https://pypi.org/project/flaskforge-cli/"><img src="https://img.shields.io/pypi/v/flaskforge-cli" alt="PyPI version"></a>
</p>

<p align="center"><a href="https://github.com/dvrone/flaskforge/blob/main/README.md">English</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.zh.md">简体中文</a> | <b>日本語</b> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.de.md">Deutsch</a> | <a href="https://github.com/dvrone/flaskforge/blob/main/README.ru.md">Русский</a></p>

flaskforge は、大規模開発に適した構成の Flask プロジェクト
（アプリケーションファクトリ、環境ごとの設定、Django 風の `INSTALLED_APPS`、テスト、Docker）を生成し、
コマンド一つで Flask 拡張を組み込みます。

```bash
pipx install flaskforge-cli          # または: pip install flaskforge-cli
flaskforge startproject shop --preset web
cd shop
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py makemigrations -m "initial" && python manage.py migrate
python manage.py createsuperuser
python manage.py runserver           # http://127.0.0.1:8000
```

PyPI パッケージ名は **`flaskforge-cli`** です。コマンド名と Python パッケージ名は `flaskforge` です。
Python 3.9 以上が必要です。

インストール済みの CLI のバージョンは `flaskforge --version` で確認できます。

## コマンド

### グローバル: `flaskforge ...`

| コマンド | 説明 |
| --- | --- |
| `startproject NAME [DIR] [--preset P] [-e EXT,...] [--install] [--force] [--dry-run]` | プロジェクトを作成します。プリセット: `minimal`（デフォルト）、`web`、`api`、`full`。`-e` または `--with` で、選んだプリセットに拡張を追加できます。 |
| `startapp NAME [--api] [--force]` | `apps/` 配下にアプリを作成し、`INSTALLED_APPS` に登録します。`--force` は新しいアプリディレクトリ外の生成ファイル（`tests/test_NAME.py` など）を上書きできますが、既存のアプリディレクトリは置き換えられません。 |
| `add EXT... [--no-install] [--force]` | 拡張を `pip install` し、プロジェクトに組み込みます。複数指定する場合はスペースで区切ります（例: `flaskforge add sqlalchemy login`）。 |
| `extensions` | 対応している拡張とプリセットを一覧表示します。チェックマークは現在のプロジェクトで設定済みであることを示すもので、Python パッケージがインストール済みという意味ではありません。 |

`startapp`、`add`、`extensions` は、プロジェクト内のどのサブディレクトリからでも実行できます。

`flaskforge startproject --install` は、生成された `requirements-dev.txt` の内容を、FlaskForge を実行している Python 環境にインストールします。FlaskForge を pipx でインストールした場合は、上記の手順でプロジェクトの仮想環境に依存パッケージをインストールしてください。

`flaskforge add --no-install` は `pip install` を省略しますが、拡張の設定と requirements ファイルの更新は行います。ドライランではありません。

### プリセット

| プリセット | 含まれる拡張 |
| --- | --- |
| `minimal` | なし |
| `web` | `sqlalchemy`、`migrate`、`login`、`wtf` |
| `api` | `sqlalchemy`、`migrate`、`marshmallow`、`cors`、`jwt`、`limiter` |
| `full` | `sqlalchemy`、`migrate`、`login`、`wtf`、`mail`、`cors`、`jwt`、`cache`、`limiter`、`babel`、`marshmallow`、`admin`、`compress`、`debugtoolbar` |

プリセットに拡張を追加するには `-e`/`--with` を使います。`-e socketio,talisman` と `-e socketio -e talisman` のどちらの書き方も可能です。`socketio` と `talisman` はどのプリセットにも含まれないため、`-e` または `flaskforge add` で追加してください。

### プロジェクトレベル: `python manage.py ...`

以下のコマンドに加えて、`startapp`、`add`、`extensions` もここで使えます。プロジェクトの作成には `flaskforge startproject` を使ってください。

| コマンド | 説明 |
| --- | --- |
| `runserver [-h HOST] [-p PORT] [--debug/--no-debug] [--reload/--no-reload]` | 開発サーバーを起動します（デフォルトは `127.0.0.1:8000` で待ち受け）。デバッグモードのデフォルトはアプリの設定に従い、自動リロードのデフォルトは最終的なデバッグ設定に従います。 |
| `makemigrations [-m MSG]` | マイグレーションを作成します。`migrations/` ディレクトリが存在しない場合に限り、生成前に `init` を実行します。 |
| `migrate [--revision REV]` | `REV` までマイグレーションを適用します（デフォルト: `head`） |
| `rollback [--revision REV]` | `REV` までマイグレーションを戻します（デフォルト: `-1`、1 リビジョン前） |
| `createsuperuser` | 管理者ユーザーを作成します（`login` がインストールされている場合） |
| `test [LABEL...] [pytest args]` | `APP_ENV=testing` でテストを実行します（下記参照） |
| `check` | アプリを読み込み、Blueprint とルートの数を表示します（組み込みの `static` エンドポイントは除く）。ルートを個別に一覧するには `routes` を使います。 |
| `shell`、`routes`、`run` | Flask の組み込みコマンド |

`makemigrations`、`migrate`、`rollback` には `migrate` 拡張が必要です。デフォルトの `minimal` プロジェクトでは `python manage.py add migrate` で追加してください。

#### テストの実行

`manage.py test` には pytest が必要です。インストールされていない場合は、プロジェクトの環境で `python -m pip install -r requirements-dev.txt` を実行してください。

```bash
python manage.py test                       # すべてのテスト
python manage.py test products              # tests/test_products.py（アプリ名またはトピック名）
python manage.py test products accounts     # 複数のラベル
python manage.py test products -x -k create # ラベル以降の引数は pytest に渡されます
python manage.py test tests/test_main.py::test_health   # パスやノード ID も指定可能
```

相対テストパスは、`manage.py` があるディレクトリを基準に解決されます。
ラベルは先頭に指定します。ラベル `x` は、一致するすべてのパス（`tests/test_x.py`、`tests/x/`、`apps/x/tests/`、`apps/x/tests.py`）を pytest に渡します。不明なラベルは、何も実行せずに黙って終わるのではなく、エラーになります。
シェルや `.env` の内容にかかわらず、テストは常に `APP_ENV=testing`（インメモリ SQLite、CSRF とレート制限は無効）で実行されるため、開発用データベースには一切触れません。終了コードは pytest のものがそのまま返るので、CI でも使いやすくなっています。

### 既存ディレクトリでの初期化（クローンしたばかりの git リポジトリなど）

```bash
git clone git@github.com:you/flask-notes-app.git && cd flask-notes-app
flaskforge startproject flask_notes . --preset web --dry-run  # まずプレビュー
flaskforge startproject flask_notes . --preset web            # 問題なければ適用
```

現在のフォルダ名がプロジェクト名として有効な場合、`flaskforge startproject .` はその名前を使ってその場にプロジェクトを生成します。プロジェクト名は ASCII 文字で始める必要があり、使用できるのは ASCII の英字、数字、ハイフン、アンダースコアのみです。

`startproject` は空でないディレクトリでも動作します。デフォルトでは既存のファイルを上書きしません。

| 既存ファイル | 動作 |
| --- | --- |
| `README.md`、`AGENTS.md` | そのまま保持されます |
| `.gitignore` | 不足している項目が追記されます（既存の行が先頭のまま） |
| `.env`、`.env.example` | 不足している `KEY=value` が追記されます（既存の値は保持） |
| `.git/`、`LICENSE`、flaskforge が生成しないファイル | 変更されません |
| その他の flaskforge が生成するファイル（`manage.py`、`config/settings.py` など） | **競合** |

すべての競合は、何かを書き込む前に検出されます。競合がある場合は一覧を表示し、ファイルを一切変更せずに終了します。該当ファイルを退避するか、`--force` を指定して上書きしてください（`README.md`、`AGENTS.md`、`.gitignore`、`.env` 系ファイルはその場合も保持され、ディレクトリが置き換えられることはありません）。`--dry-run` を使うと、何も書き込まずに結果をプレビューできます。競合が報告されてもプレビューは正常終了することがあるため、適用前に出力を確認してください。
`--install` を指定していても、`--dry-run` では依存パッケージはインストールされません。

## 生成されるディレクトリ構成

```
config/settings.py   Base / Development / Testing / Production の設定、INSTALLED_APPS
core/__init__.py     create_app() ファクトリ。INSTALLED_APPS の全アプリを読み込む
core/extensions.py   拡張のインスタンス（db、login_manager など）。`add` が追記する
apps/<name>/         views.py (bp)、models.py。テストは tests/ に配置
templates/ static/   共有テンプレート（base.html）と静的ファイル
tests/               pytest（app/client フィクスチャ付き）
wsgi.py Dockerfile .env AGENTS.md
```

`AGENTS.md` は AI コーディングエージェント（Claude Code、Codex、Cursor など）にプロジェクトの仕組みを伝えます。手作業で配線せず `manage.py` コマンドを使うこと、`# forge:` マーカーを残すこと、`manage.py test` を実行すること、セキュリティのデフォルト設定を維持することが記載されています。LLM 向けの flaskforge 自体の説明は [`llms.txt`](https://raw.githubusercontent.com/dvrone/flaskforge/main/llms.txt) にあります。

アプリ名には `user_profiles` のような小文字の snake_case を使ってください。ハイフンは使用できません。

`startapp products` は `/products/` に HTML ページを作成し、`apps/products/templates/products/` にテンプレートを生成します。`startapp products --api` の場合、初期ルートは `/api/products/` で JSON を返し、HTML テンプレートは生成されません。

`INSTALLED_APPS` の各アプリは自動的に読み込まれます。

| ファイル | 役割 |
| --- | --- |
| `models.py` | ORM とマイグレーションがモデルを認識できるようにインポートされます |
| `events.py` | インポートされます（Flask-SocketIO のハンドラーなど） |
| `admin.py` | インポートされます（Flask-Admin のモデルビュー。Django の `admin.py` に相当） |
| `views.py` | `bp` または空でない `blueprints` リストを定義します。両方ある場合は、空でないリストが優先されます。 |
| `commands.py` | `commands = [...]` が CLI に追加されます |

アプリ名は複数形、クラス名は単数形です。`startapp products` は `apps/products/`（URL は `/products/`、テンプレートは `products/`）を作成し、`Product`、`ProductForm`、`ProductSchema` を用意します。snake_case の名前は最後の単語だけが単数形になります（`blog_categories` -> `BlogCategory`）。不規則な複数形（`people` -> `Person`）や不可算名詞（`news` -> `News`）にも対応しています。

`/api` 配下にマウントされた Blueprint は CSRF の対象外です（トークン認証の JSON API）。

## 対応している拡張

| キー | パッケージ | 備考 |
| --- | --- | --- |
| `sqlalchemy` | Flask-SQLAlchemy | `db` と、`core/mixins.py` の `TimestampMixin` |
| `migrate` | Flask-Migrate | `sqlalchemy` が必要 |
| `login` | Flask-Login | `apps/accounts` を生成（User、登録、ログイン、ログアウト、`createsuperuser`） |
| `admin` | Flask-Admin | 管理画面は `/admin`。**`is_admin` ユーザーのみアクセス可能**。`login` が必要 |
| `wtf` | Flask-WTF | フォームとグローバルな CSRF 保護 |
| `mail` | Flask-Mail | |
| `cors` | Flask-CORS | `/api/*` に適用 |
| `jwt` | Flask-JWT-Extended | |
| `cache` | Flask-Caching | |
| `limiter` | Flask-Limiter | |
| `babel` | Flask-Babel | |
| `marshmallow` | Flask-Marshmallow | `sqlalchemy` が必要 |
| `socketio` | Flask-SocketIO | `runserver` は自動的に `socketio.run()` を使います。デフォルトでは同一オリジンの接続のみ許可されます。別オリジンのフロントエンドを使う場合は、`.env` で `SOCKETIO_CORS_ORIGINS`（カンマ区切り）を設定してください。ハンドラーは `apps/<name>/events.py` に記述します |
| `debugtoolbar` | Flask-DebugToolbar | 開発用の依存パッケージ。`DEBUG=True` の場合のみ有効 |
| `talisman` | Flask-Talisman | 本番環境では HTTPS を強制 |
| `compress` | Flask-Compress | |

依存関係は自動的に解決されます（`add admin` は `login` と `sqlalchemy` も追加します）。
新しい拡張を増やすには、`src/flaskforge/registry.py` に `Extension(...)` のエントリを一つ追加します。

### 管理画面

新規プロジェクトでは、管理者を作成する前に、最初のデータベースマイグレーションを作成して適用してください。

```bash
python manage.py add admin migrate
python manage.py makemigrations -m "accounts"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
# /accounts/login でサインインしてから /admin/ を開きます
```

accounts のマイグレーションが適用済みの場合は、`makemigrations` と `migrate` を省略してください。

自分のアプリのモデルは `apps/<name>/admin.py` で登録します（`admin` がインストールされていれば、`startapp` が自動生成します）。必ず `core/admin_views.py` の `SecureModelView` を使ってください。素の Flask-Admin ビューにはアクセス制御がありません。未ログインの訪問者はログインページにリダイレクトされ、ログイン済みの非管理者には `403` が返ります。

環境に Flask-Babel がインストールされている場合は、`add babel` も実行してください。Flask-Admin が自動的に Flask-Babel を使うため、初期化が必要です。

## 仕組み

`add` は、`core/extensions.py` と `config/settings.py` の `# forge:...` マーカーコメントの上にコードを挿入します。これらのコメントは削除しないでください。操作は冪等で（同じコマンドを 2 回実行しても何も変わりません）、`--force` を指定しない限り既存ファイルは上書きされません。
プロジェクトのメタデータは `.flaskforge.json` に保存されます。そこに記録済みの拡張は、`add --force` でも再インストールや再設定は行われません。

## 開発

```bash
git clone https://github.com/dvrone/flaskforge.git && cd flaskforge
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

CI は Python 3.9〜3.13 でテストを実行し、クリーンな環境でパッケージをビルドしてインストールしたうえで、full プリセットのプロジェクトを生成してそのテストを実行します。ワークフローは `main` へのプッシュ時とプルリクエスト時に実行されます。

### リリース

```bash
# pyproject.toml と src/flaskforge/__init__.py のバージョンを上げてから:
rm -rf dist && python -m build && twine upload dist/*
git commit -am "Release X.Y.Z" && git tag vX.Y.Z && git push origin main --tags
```

## ライセンス

[LICENSE](https://github.com/dvrone/flaskforge/blob/main/LICENSE) を参照してください。
