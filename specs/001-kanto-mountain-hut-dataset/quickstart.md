# Quickstart: 関東の山小屋データセット

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

コマンドは [contracts/cli.md](contracts/cli.md)、出力は [contracts/dataset.md](contracts/dataset.md) を見る。リポジトリのルートで実行する。

## 前提

- mise を有効にしたシェルで、`mise install`、`uv sync --project data`
- 実データでの通しには、Cloudflare のアカウント ID を `CLOUDFLARE_ACCOUNT_ID` に、Workers AI を使える API トークンを `CLOUDFLARE_API_TOKEN` に設定する。

## 1. 外部に接続しない検証

```bash
uv run --project data ruff check data
uv run --project data ruff format --check data
uv run --project data ty check --project data
uv run --project data pytest data/tests
uv run --project data yamagoya-data schema
git diff --exit-code data/schema
```

すべて成功し、JSON Schema に差分がない。テストは固定の入力で、受け入れシナリオ（US1・US2）を確かめる。

## 2. 実データでの通し

`yd` は `uv run --project data yamagoya-data` の略。実データはコミットしない。

公式サイト以外の出典（環境省・都県・市町村の一覧）は、使う前にサイトごとに規約・ライセンス（自動での収集・AI での利用・転載のどれかを、法で認められた場合の例外なしに禁じていないか）を確かめて記録し、`使える` 場合に限り使う（[data-model.md](data-model.md) の「出典の規約の確認」）。robots.txt は、プログラムが取得するときに確かめる。

1. 環境省の一覧表と都県・市町村の一覧ごとに、サイトの規約・ライセンスを確かめて出典の規約の確認に記録してから、`yd import-list --url <一覧の URL>`
2. 記録は [contracts/cli.md](contracts/cli.md) の記録のパスに置く。公式サイトの URL を持たない候補に公式サイトの URL を書き加え、一覧のリンク先が公式サイトでない候補の URL を書き換え、公式サイトごとに施設の記録（公式サイト・公式サイトの規約の確認・種別・廃業）を書く。複数のページを持つ施設は、公式サイトの URL をディレクトリ（`/` で終わる URL）で書く。一覧を取り込み直したら、その一覧の候補が置き換わるので、名前が変わった候補への公式サイトの URL の書き加えと、一覧のリンク先が公式サイトでない候補の書き換えをやり直す。取り込み直しでまとまる候補がなくなった施設があると `build` が止まるので、その施設の記録を消すか、公式サイトの URL を直す。
3. `yd build`。Workers AI の無料枠の1日の上限で止まったら、上限が戻った（00:00 UTC）あとに `yd build --resume` で続きから再開する。1日に20施設ほどなので、数日に分けて回す。休業はバッチを始めた日の年と比べるので、年末年始をまたいで回さない。
4. `uvx check-jsonschema --schemafile data/schema/dataset.schema.json <出力先>/dataset.json`。`dataset.json` の施設を名前と都県で並べ、同じ施設が2件ないことと、都県に関東の1都6県がない施設がないことを、出典と照らして確かめる。`position` が `null` でない施設の数と、収録した施設に占める割合を数える。
5. 比較の一覧を記録し（比較 ID ごとに、対象か（関東の営業小屋・避難小屋で、規約で使える公式サイトがあり、廃業が公式に確かめられていないか）と施設 ID）、`yd evaluate`

期待する結果:

- 4.の検証が成功し、出典のない値がなく、重複と関東の外の施設がない（SC-002、SC-004）。そのバッチの取得・構造解析の記録の値がすべて出典と取得日時付きで出ることは、固定の入力のテスト（US1・US2）で確かめる。
- 4.で、位置を持つ施設の数と割合が分かる（SC-005。目標の値は置かない）。
- 5.の収録率が90%以上（SC-001）。
- `excluded.json` で、収録しなかった施設とその理由、見つけた施設の数が分かる（SC-007）。
- 無作為に選んだ30件の値が、出典と同じ意味である（SC-003）。
