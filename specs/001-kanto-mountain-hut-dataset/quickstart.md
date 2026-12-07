# Quickstart: 関東の山小屋データセット

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

実装が spec を満たすことを確かめる手順。コマンドの詳細は [contracts/cli.md](contracts/cli.md)、出力の形は [contracts/dataset.md](contracts/dataset.md) を見る。コマンドはリポジトリのルートで実行する。

## 前提

- mise で固定した Python と uv を入れる: `mise install`
- 依存を入れる: `uv sync --project data`
- 実データでの通し（2.）では、Google AI Studio で Gemini API のキーを作り、環境変数 `GEMINI_API_KEY` に設定する。キーはコミットしない。

## 1. 外部に接続しない検証

```bash
uv run --project data ruff check data
uv run --project data ruff format --check data
uv run --project data ty check data
uv run --project data pytest data/tests
uv run --project data yamagoya-data schema --output-dir data/schema
git diff --exit-code data/schema
```

期待する結果: すべて成功し、JSON Schema に差分がない。テストは固定の入力（`data/tests/fixtures/`）だけで、spec の受け入れシナリオ（US1〜US3）を確かめる。

## 2. 実データでの通し

実データは作業データの置き場所にだけ置き、コミットしない。`yd` は `uv run --project data yamagoya-data` の略。

1. 環境省の一覧表を取り込む: [research.md](research.md) の10.の規約が変わっていないことを確かめてから、PDF を保存して `yd import-env-list <PDF>`
2. 都県・市町村の公式の一覧の施設を、候補として人が記録する。
3. 候補を施設にまとめ、施設ごとに種別、公式サイト、規約の確認、位置、休業・廃業を人が記録する（[data-model.md](data-model.md) の「人が書く記録」）。
4. 取得して取り出す: `yd fetch`、`yd extract`。`extract` が個人情報の確認のない取得を一覧で示したら、本文ごとに確かめて施設の記録の個人情報の確認に書き、`yd extract` をもう一度実行する。API の上限で止まったときも、もう一度実行して続ける。
5. 出力する: `yd build`
6. 出力を JSON Schema で確かめる: `uvx check-jsonschema --schemafile data/schema/dataset.schema.json <出力先>/dataset.json`
7. 比較の一覧を人が記録し、評価する: `yd evaluate`

期待する結果:

- 6.が成功する（SC-002、SC-004 の形の検証）。
- 7.の収録率が90%以上（SC-001）。
- `excluded.json` に、収録しなかった施設がすべて理由とともに載り、理由ごとの件数と割合が分かる（SC-007）。
- 出力から無作為に選んだ30件の値を、出典を開いて人が確かめ、すべてが出典と同じ意味である（SC-003）。
