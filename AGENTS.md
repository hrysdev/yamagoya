# AGENTS.md

山小屋マップ（yamagoya-map）でコーディングエージェントが作業するための手引き。人間向けの説明は README.md、開発原則は `.specify/memory/constitution.md`、要件と設計は `specs/` にある。この文書は「どう作業するか」だけを書く。

人間からの指示は、この文書より優先する。

## プロジェクト概要

- 関東の宿泊営業する山小屋を地図で探し、営業期間・料金・予約方法と、その出典・鮮度を確認できる個人用 Web アプリ。
- 詳細は `specs/000-product/requirements.md`。
- 設計書駆動（GitHub Spec Kit）で開発する。設計書にない振る舞いは実装しない。

## リポジトリ構成

<!-- TBD: constitution と 001 の plan で確定したら埋める -->

| パス | 内容 | 言語 |
|---|---|---|
| `specs/000-product/` | プロダクト全体の要件 | - |
| `specs/NNN-*/` | 機能ごとの spec / plan / tasks | - |
| `.specify/` | Spec Kit 本体（テンプレート・スクリプト・憲法） | - |
| `packages/data/`（予定） | OSM 取り込み・公式サイト収集・統合・データセット出力 | Python |
| `apps/web/`（予定） | 地図と詳細表示 | TypeScript |

- パッケージ固有の手順が増えたら、そのパッケージに `AGENTS.md` を置く。編集するファイルに最も近い `AGENTS.md` が優先される。

## 開発環境

- ランタイム（python・node・uv・pnpm）はリポジトリ直下の `mise.toml` で固定する。`mise install` で揃える。
- Python の依存は uv workspace（ルートの `pyproject.toml` と `uv.lock`）、TypeScript の依存は pnpm workspace で管理する。
- グローバルにツールを入れない。`uv tool install`、`npm i -g`、`pip install`、`brew install` は使わない。
- lint・format・test のツールは uv / pnpm の dev 依存として固定する。
- たまにしか使わない CLI は都度実行する。
  - Spec Kit: `uvx --from git+https://github.com/github/spec-kit.git@v1.4.7 specify <command>`

## コマンド

<!-- TBD: 構成が決まったら実際のコマンドに置き換える -->

```sh
# セットアップ
mise install
uv sync
pnpm install

# Data（Python）
uv run ruff format && uv run ruff check
uv run pytest path/to/test_file.py

# Web（TypeScript）
pnpm --filter web lint
pnpm --filter web test
pnpm --filter web dev
```

- 変更したパッケージのチェックとテストを、作業を終える前に必ず実行し、失敗したら直してから終える。
- リポジトリ全体のテストは、頼まれたときか CI に任せる。

## コードスタイル

<!-- TBD: constitution で確定したら埋める -->

- Python: 型ヒント必須。整形と lint は ruff に従う。
- TypeScript: `strict` を有効にする。`any` を使わない。
- コメントは「なぜ」が自明でないときだけ書く。
- 周囲のコードの書き方・命名に合わせる。

## テスト

- 受け入れ条件（AC-xx）ごとに、それを検証するテストを書く。テスト名か docstring に AC の ID を入れる。
- 外部サイトや OSM への実アクセスをテストに含めない。固定の入力データ（fixture）を使う。
- 実データを fixture にしない。最小限の合成データを使う。

## アーキテクチャの境界

- Data は、統一スキーマの静的データセットを出力するところまでを担う。
- Web はデータセットを読むだけ。Web から OSM や公式サイトにアクセスしない。
- Data と Web の間の契約（スキーマ・欠損の表現・来歴）は spec の contracts を唯一の正とし、両側の型はそこから作る。

## セキュリティとデータの扱い

- 秘密情報（API キー、トークン）をコミットしない。`.env` はコミットしない。
- 実データ（OSM 由来・公式サイト由来）を公開リポジトリにコミットしない（`specs/000-product/requirements.md` 8章）。
- 公式サイトの収集は、対象リストに登録済みの URL だけに行う。リストにないサイトへアクセスするコードを書かない。
- 収集処理には、ホストごとの頻度上限と失敗時の挙動を必ず入れる（詳細は 002 の spec）。

## 設計書駆動の進め方

- 機能は Spec Kit の流れで進める: `/speckit-specify` → `/speckit-clarify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` → 人間の承認 → `/speckit-implement`。
  - Claude Code では `/speckit-*`、Codex では `$speckit-*` で呼ぶ。
- 設計の抜けや矛盾を見つけたら、実装を進めずに該当 spec の「未決事項」に書き、人間に確認する。
- 設計書を書いたモデルと、それをレビューするモデルは分ける（Claude と Codex）。

## Issue・PR・コミット

- タイトルは Issue・PR・コミット共通で `<type>(<scope>): <要約>`（Conventional Commits）。要約は日本語で、末尾に句点を付けない。
  - type: `feat` / `fix` / `spec` / `docs` / `refactor` / `test` / `chore` / `ci`
  - scope: `data` / `web` / `specs` / `repo`
  - 例: `feat(data): OSM から関東の山小屋を取り込む`
- Issue は `.github/ISSUE_TEMPLATE/` のフォームを使う。機能の Issue には spec のパスと US / AC の ID を書く。
- PR は `.github/pull_request_template.md` に沿って書く。関連する spec と AC、検証の方法と結果を必ず書く。
- 1つの PR は1つの目的にする。前の PR に依存する場合は、その PR のブランチを base にして積む。
- PR のレビューは、実装していない側のモデルが行う。
- コミットメッセージの本文には「なぜ」を書く。

## 境界

### 常にやる

- 作業を終える前に、変更したパッケージのチェックとテストを実行する。
- 設計を変えたら、同じ PR で設計書も更新する。

### 先に人間に確認する

- 新しい依存やツールの追加、ランタイムのバージョン変更
- spec・constitution の決定事項の変更
- 新しい収集対象サイトの追加
- PR の作成（頼まれたときだけ作る）

### やらない

- グローバルへのツールのインストール
- 実データ・秘密情報のコミット
- 登録されていないサイトへのアクセスや、頻度上限のない収集
- `CLAUDE.md` や `CLAUDE.local.md` の作成（置くと Claude Code が `AGENTS.md` を読まなくなる）

## この文書の更新

- エージェント向けの指示はこの `AGENTS.md` だけに書く。Claude Code も Codex も直接読む。
- 構成・コマンド・規約が変わったら、同じ PR でこの文書も更新する。
