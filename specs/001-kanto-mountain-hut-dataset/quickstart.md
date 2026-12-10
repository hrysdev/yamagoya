# Quickstart: 関東の山小屋データセット

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

コマンドは [contracts/cli.md](contracts/cli.md)、出力は [contracts/dataset.md](contracts/dataset.md) を見る。リポジトリのルートで実行する。

## 前提

- `mise install`、`uv sync --project data`
- 実データでの通しには、Google AI Studio で作った Gemini API のキーを `GEMINI_API_KEY` に設定する。

## 1. 外部に接続しない検証

```bash
uv run --project data ruff check data
uv run --project data ruff format --check data
uv run --project data ty check data
uv run --project data pytest data/tests
uv run --project data yamagoya-data schema
git diff --exit-code data/schema
```

すべて成功し、JSON Schema に差分がない。テストは固定の入力で、受け入れシナリオ（US1〜US3）を確かめる。

## 2. 実データでの通し

`yd` は `uv run --project data yamagoya-data` の略。実データはコミットしない。

公式サイト以外の出典（環境省・都県・市町村の一覧）は、使う前にサイトごとに規約・ライセンス（取得・保存・LLM への送信を許すか）を確かめて記録し、`使える` 場合に限り使う（[data-model.md](data-model.md) の「出典の規約の確認」）。robots.txt は、プログラムが取得するときに確かめる。

1. 環境省の一覧表のサイトの規約・ライセンスを確かめて出典の規約の確認に記録してから、`yd import-moe-list --url <PDF の URL>`
2. 都県・市町村の一覧ごとに、サイトの規約・ライセンスを同じように記録してから（一覧に個人の氏名が載っていれば `使えない` にする）、`yd import-list --url <一覧の URL>`
3. 記録は [contracts/cli.md](contracts/cli.md) の記録のパスに置く。公式サイトの URL を持たない候補に公式サイトの URL を書き加え、公式サイトごとに施設の記録（種別・公式サイト・公式サイトの規約と個人の氏名の確認・廃業）を書く。
4. `yd build`。API の上限で止まったら、`yd build --resume` で続きから再開する。
5. `uvx check-jsonschema --schemafile data/schema/dataset.schema.json <出力先>/dataset.json`。`dataset.json` の施設を名前と都県で並べ、同じ施設が2件ないことと、都県に関東の1都6県がない施設がないことを、出典と照らして確かめる。
6. 比較の一覧を記録し（比較 ID ごとに、対象か（関東の営業小屋・避難小屋で、規約で使える公式サイトがあり、廃業が公式に確かめられていないか）と施設 ID）、`yd evaluate`

期待する結果:

- 5.の検証が成功し、出典のない値がなく、重複と関東の外の施設がない（SC-002、SC-004）。そのバッチの取得・構造解析の記録の値がすべて出典と取得日時付きで出ることは、固定の入力のテスト（US3）で確かめる。
- 6.の収録率が90%以上（SC-001）。
- `excluded.json` で、収録しなかった施設と理由ごとの件数が分かる（SC-007）。
- 無作為に選んだ30件の値が、出典と同じ意味である（SC-003）。
