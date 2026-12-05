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

## ツール管理

- グローバルにツールを入れない（`uv tool install`、`npm i -g`、`pip install` は禁止）。
- mise はランタイム（python、node、uv、pnpm）のバージョン固定だけに使う。
- lint・format・test などのツールは、uv / pnpm の dev 依存としてプロジェクト内に固定する。
- たまにしか使わない CLI は都度実行する。Spec Kit: `uvx --from git+https://github.com/github/spec-kit.git@v1.4.7 specify <command>`
