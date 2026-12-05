# AGENTS.md

## 設計書駆動の開発

要件と設計は `specs/` に置き、実装の唯一の根拠にする。プロダクト全体の要件は `specs/000-product/` に、機能ごとの spec・plan・tasks は `specs/<番号>-<機能名>/` に置く。開発原則は `.specify/memory/constitution.md` に従う。

機能は GitHub Spec Kit の次の手順で進める。

1. `speckit-specify` で spec を書く。
2. `speckit-clarify` で spec の曖昧な点を解消する。
3. `speckit-plan` で plan を作る。
4. `speckit-tasks` で tasks を作る。
5. `speckit-analyze` で spec・plan・tasks の整合を確かめる。
6. `speckit-implement` で実装する。

Claude Code では `/speckit-<名前>`、Codex では `$speckit-<名前>` で呼び出す。

手順1〜5で作る設計書は、実装とは別の PR にまとめる。spec と plan は、書いたモデルとは別のモデルがレビューする。設計書の PR は、別のモデルのレビューに加えて人間の承認を得てからマージする。設計書の PR がマージされてから、手順6の実装に入る。実装の PR は、tasks に書かれたユーザー機能ごとに分ける。

設計書にない振る舞いは実装しない。実装中に設計の抜けや矛盾を見つけたら、実装を進めずに該当する spec の未決事項に書き、人間に確認する。人間が設計の変更を承認した場合に限り、実装と同じ PR で spec・plan・tasks も更新してよい。

## ツール管理

ツールはグローバルにインストールしない。`uv tool install`、`npm install -g`、`pip install` は使わない。ランタイム（Python、Node.js、uv、pnpm）のバージョンは mise で固定する。lint・format・test のツールは、uv や pnpm の dev 依存としてプロジェクト内に固定する。たまにしか使わない CLI は、インストールせずに都度実行する。Spec Kit の CLI は `uvx --from git+https://github.com/github/spec-kit.git@v1.4.7 specify <command>` で実行する。

ディレクトリ構成や開発に使うコマンドを変えた PR では、同じ PR でこの AGENTS.md も更新する。
