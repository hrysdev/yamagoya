# AGENTS.md

ここに書いた規約は既定値で、開発者の指示や好みが優先する。

## 設計書駆動の開発

要件と設計は `specs/` に置き、実装の唯一の根拠にする。機能ごとの spec・plan・tasks は `specs/<番号>-<機能名>/` に置く。開発原則は `.specify/memory/constitution.md` に従う。

機能は GitHub Spec Kit の次の手順で進める。

1. `speckit-specify` で spec を書く。
2. `speckit-clarify` で spec の曖昧な点を解消する。
3. `speckit-plan` で plan を作る。
4. `speckit-tasks` で tasks を作る。
5. `speckit-analyze` で spec・plan・tasks の整合を確かめる。
6. `speckit-implement` で、tasks のユーザー機能を1つずつ実装する。呼び出すときに対象のユーザー機能を引数で指定し、その範囲だけを実装して完了を確かめる。tasks の Setup・Foundational にある共通の基盤は、ユーザー機能より先に、それだけで実装する。
7. ユーザー機能をすべて実装したら、`speckit-converge` で実装と設計書を比べ、残りの作業を tasks に足す。`speckit-implement` と `speckit-converge` を、Converged になるまで繰り返す。

Claude Code では `/speckit-<名前>`、Codex では `$speckit-<名前>` で呼び出す。

手順1〜5で作る設計書は、実装とは別の PR にまとめる。設計書の PR は、人間が内容を確かめてマージする。設計書の PR がマージされてから、手順6の実装に入る。実装の PR は、tasks に書かれたユーザー機能ごとに分ける。

設計書にない振る舞いは実装しない。実装中に設計の抜けや矛盾を見つけたら、実装を進めずに、spec の該当する箇所に `[NEEDS CLARIFICATION: <質問>]` を書き、人間に確認する。人間が設計の変更を承認した場合に限り、実装と同じ PR で、spec を直し、plan と tasks を作り直すか直して、`speckit-analyze` で整合を確かめてから実装を続けてよい。実装を、それと食い違う spec のまま残さない。

テストは、このリポジトリで書いたロジックだけを対象にする。ライブラリやパッケージの振る舞いは、それぞれでテストされているので、改めてテストしない。

## ツール管理

ツールはグローバルにインストールしない。`uv tool install`、`npm install -g`、`pip install` は使わない。ランタイム（Python、Node.js、uv、pnpm）のバージョンは mise で固定する。lint・format・型検査・test のツールは、uv や pnpm の dev 依存としてプロジェクト内に固定する。たまにしか使わない CLI は、インストールせずに都度実行する。Spec Kit の CLI は `uvx --from specify-cli==1.4.8 specify <command>` で実行する。

依存の更新は Dependabot で行う。依存のマニフェスト（`pyproject.toml`、`package.json`）や GitHub Actions のワークフローを初めて追加する PR で、同じ PR で `.github/dependabot.yml` にそのエコシステムを追加する。

## ディレクトリ構成とコマンド

| パス | 内容 |
|---|---|
| `mise.toml` | ランタイム（Python、uv）の版 |
| `specs/` | 設計書 |
| `data/` | Python のデータ処理（scope `data`）。自分の `pyproject.toml` と `uv.lock` を持つ uv のプロジェクト |
| `data/src/yamagoya_data/` | CLI `yamagoya-data` のソース |
| `data/tests/` | テスト（`unit/`、`integration/`、手で作った固定の入力の `fixtures/`） |

コマンドは、mise を有効にしたシェルで、リポジトリのルートで実行する。

```bash
mise install                              # ランタイムを入れる
uv sync --project data                    # 依存を入れる
uv run --project data ruff check data     # lint
uv run --project data ruff format --check data  # format の確認
uv run --project data ty check --project data  # 型検査
uv run --project data pytest data/tests   # テスト
```

## 文書

`README.md` は [Standard Readme](https://github.com/RichardLitt/standard-readme/blob/main/spec.md) の仕様に従う。仕様の節だけを使い、独自の節は作らない。本文は日本語で書く。見出しは、仕様の例外として、翻訳せずに仕様の英語の名前のままにする。冒頭の短い説明は、GitHub のリポジトリの Description と同じにする。

ルートの `CLAUDE.md` には `@AGENTS.md` だけを書き、エージェント向けの規約はこのファイルにだけ書く。個人用の `CLAUDE.local.md` を置いても、Claude Code に規約が読まれるようにするためである。

ディレクトリ構成や開発に使うコマンドを変えた PR では、同じ PR でこの AGENTS.md も更新する。

## Issue・PR・コミットの書き方

### タイトル

タイトルは Issue・PR・コミットで共通の形式にする。

```
<type>(<scope>): <要約>
```

type には変更の種類を、scope には変更した範囲を、それぞれ次の表から選んで書く。変更が複数の範囲にまたがる場合は、主な範囲を書くか、scope を省略してよい。設計書を変更するときは、その設計が対象とする範囲を scope に書く。要約の末尾に句点は付けない。

| type | 使う場面 |
|---|---|
| `feat` | 機能を追加する |
| `fix` | 不具合を修正する |
| `spec` | 設計書（`specs/`）を追加・変更する |
| `docs` | 設計書以外の文書を変更する |
| `refactor` | 振る舞いを変えずにコードを整理する |
| `test` | テストを追加・修正する |
| `chore` | 設定・依存関係などを変更する |
| `ci` | CI の設定を変更する |

| scope | 範囲 |
|---|---|
| `data` | Python のデータ処理 |
| `app` | TypeScript の Web アプリ |
| `repo` | リポジトリ全体の設定 |

### ブランチ

ブランチ名は `<type>/<内容>` とし、内容は英語の kebab-case で書く。type はタイトルと同じものを使う。Spec Kit の機能に対応するブランチでは、内容を `<番号>-<機能名>` で始め、`specs/` のディレクトリ名と揃える。

### Issue

Issue は、アカウントに共通の Issue テンプレート（[hrysdev/.github](https://github.com/hrysdev/.github)。GitHub の標準の「Bug report」と「Feature request」）で書く。不具合は Bug report、機能の実装・設計書の追加や変更・構想や質問は Feature request を使い、どちらにも当たらない作業は空の Issue で書く。種類と範囲のラベルは、メンテナーが手で付ける。

機能の Issue には、どの設計書のどの要件を実装するのかを書く。実装の予定がない機能の構想は、設計書には書かず、Issue に残す。設計書がまだない機能は実装に入れないので、先に設計書の追加・変更の Issue を立てる。

### PR

Issue との紐づけは、PR の本文に `Closes #<Issue 番号>` と書く。

後から参照する判断は、PR の本文に頼らず、spec の Clarifications か Issue に残す。

実装の PR は、1つのユーザー機能だけを扱う。ユーザー機能とは、利用者から見て意味のある振る舞いのまとまりで、Spec Kit の tasks ではユーザーストーリーごとのまとまりに当たる。ただし、tasks で複数のユーザー機能に共通する基盤として定義された作業（データの契約や検証など）は、それだけで1つの PR にしてよい。設計書や設定など実装以外の PR は、1つの目的だけを扱う。

PR の大きさは、追加と削除の合計で400行以内を目安にする。ロックファイル、ツールが生成したファイル、テスト用の固定データは、この行数に含めない。400行を超える場合は、ユーザー機能をさらに小さな振る舞いに分けられないかを検討し、分けられない場合は理由を本文に書く。PR は `main` を base にし、前の PR の変更に依存するときは、その PR がマージされてから作る。

### コミット

コミットメッセージは [Conventional Commits 1.0.0](https://www.conventionalcommits.org/ja/v1.0.0/) に従う。1行目にタイトルを書き、空行を挟んで本文、さらに空行を挟んでフッターを書く。

```
<type>(<scope>): <要約>

<本文>

<フッター>
```

1行目はタイトルと同じ形式で書く。本文には、差分を読めば分かる「何を変えたか」ではなく、「なぜ変えたか」を書く。1行目も本文も、各行を72桁以内に収める。全角文字は2桁と数えるので、日本語だけの行ならおよそ36文字になる。URL のように折り返せないものは、そのままでよい。

フッターには、必要に応じて次のトークンを `トークン: 値` の形式で書く。

| トークン | 書くとき | 書き方 |
|---|---|---|
| `Refs` | 関連する Issue があるとき | `Refs: #<Issue 番号>` |
| `Co-Authored-By` | AI エージェントが書いたとき | `Co-Authored-By: <モデル名> <メールアドレス>` |
| `BREAKING CHANGE` | 互換性を壊す変更をしたとき | `BREAKING CHANGE: <内容と移行方法>` |

Issue を閉じるのは PR の役目なので、コミットでは `Refs` で参照するだけにする。互換性を壊す変更をしたときは、フッターの `BREAKING CHANGE` に加えて、1行目の `:` の直前に `!` を付ける。

コミットは、利用者から見て意味のある小さな変更ごとに分ける。実装の PR では、各コミットがユーザー機能を一歩ずつ組み立てる単位になるようにする。整形だけの変更と、振る舞いを変える変更は別のコミットに分ける。

force push は、自分の PR のブランチを rebase したときに限り `--force-with-lease` で行ってよい。それ以外の force push は、先に人間に確認する。

秘密情報と実データはコミットしない。実データは、外部から取得したデータと、それから作ったものを指す。テストの固定の入力は手で作り、取得したデータの写しを使わない。`--no-verify` でフックを回避しない。
