# yamagoya-map

山小屋マップ。設計書駆動（Spec Kit）で開発するモノレポ。

## 設計書が唯一の正

- 要件・設計は `specs/` にある。`specs/000-product/` がプロダクト全体、`specs/NNN-*/` が機能ごとの spec / plan / tasks。
- 開発原則は `.specify/memory/constitution.md`。
- 設計書にない振る舞いを実装しない。設計と矛盾する実装や、設計の抜けを見つけたら、実装を進めずに該当 spec の「未決事項」に書いて人間に確認する。
- 機能は Spec Kit の流れで進める: specify → clarify → plan → tasks → analyze → 人間の承認 → implement。

## モデル間の役割

- 設計書を書いたモデルと、それをレビューするモデルは分ける（Claude と Codex）。
- PR のレビューは、実装していない側のモデルが行う。

## Issue・PR・コミット

### タイトル（Issue・PR・コミット共通）

`<type>(<scope>): <要約>` の形式（Conventional Commits）。要約は日本語で、末尾に句点を付けない。

- type: `feat`（機能）/ `fix`（不具合修正）/ `spec`（設計書の追加・変更）/ `docs`（設計書以外の文書）/ `refactor` / `test` / `chore`（設定・依存・雑務）/ `ci`
- scope: `data`（Python のデータ処理）/ `web`（TypeScript の Web アプリ）/ `specs`（設計書）/ `repo`（リポジトリ全体の設定）。複数にまたがる場合は主な方を書くか、省略する。
- 例: `feat(data): OSM から関東の山小屋を取り込む`、`spec(specs): 001 hut-dataset の spec を追加`

### Issue

- `.github/ISSUE_TEMPLATE/` のテンプレートを使う（機能・設計変更・不具合・タスク）。
- 機能の Issue には、対応する `specs/` のパスとユーザーストーリー・受け入れ条件の ID（例: US-01、AC-02a）を書く。spec がまだない機能は、先に `spec` の Issue を立てる。

### PR

- `.github/pull_request_template.md` に沿って書く。関連する spec と受け入れ条件、検証の方法と結果を必ず書く。
- 1つの PR は1つの目的にする。前の PR に依存する場合は、その PR のブランチを base にして積む。
- 関連 Issue は `Closes #番号` で紐づける。
- PR は、人間に頼まれたときだけ作る。

### コミット

- メッセージの1行目はタイトルと同じ形式。本文には「なぜ」を書く。

## 指示ファイル

- エージェント向けの指示はこの `AGENTS.md` だけに書く。Claude Code も Codex も直接読む。
- `CLAUDE.md` や `CLAUDE.local.md` を置かない。置くと Claude Code が `AGENTS.md` を読まなくなる。

## ツール管理

- グローバルにツールを入れない（`uv tool install`、`npm i -g`、`pip install` は禁止）。
- mise はランタイム（python、node、uv、pnpm）のバージョン固定だけに使う。
- lint・format・test などのツールは、uv / pnpm の dev 依存としてプロジェクト内に固定する。
- たまにしか使わない CLI は都度実行する。Spec Kit: `uvx --from git+https://github.com/github/spec-kit.git@v1.4.7 specify <command>`
