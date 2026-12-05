# Quickstart: 関東の山小屋データセット

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

実装が spec を満たすことを確かめる手順。コマンドの詳細は [contracts/cli.md](contracts/cli.md)、出力の形は [contracts/dataset.md](contracts/dataset.md) と [contracts/evaluation.md](contracts/evaluation.md) を参照する。以下のコマンドは、リポジトリのルートで実行する。

## 前提

- mise で固定した Python と uv が入っている（`mise install`）。
- 依存を入れる: `uv sync --project data`

## 1. 外部に接続しない検証

自動テストは、固定の入力（`data/tests/fixtures/`）だけで、外部に接続せずに通る（constitution IV）。

```bash
uv run --project data ruff check data
uv run --project data ruff format --check data
uv run --project data mypy data/src
uv run --project data pytest data/tests
```

期待する結果: すべて成功する。テストは spec の受け入れシナリオ（US1〜US4）と、FR-022 の人の記録の検証を含む。

JSON Schema が最新であることも確かめる。

```bash
uv run --project data yamagoya-data schema --output-dir data/schema
git diff --exit-code data/schema
```

期待する結果: 差分がない。

## 2. 実データでの通し

実データは作業データの保存先にだけ置き、コミットしない。API キーは環境変数で渡す。`yd` は `uv run --project data yamagoya-data` の略として書く。

1. 規約を確かめ直す: [research.md](research.md) の10.の各サービスの規約と料金が、変わっていないことを確かめる。Tavily の「社内の業務目的」に、開発者本人の利用が当たることも確かめる。LLM の提供元は、実データを送る前に規約を確かめて10.に追記する。
2. 市区町村の一覧を取り込む: `yd municipalities`
3. 候補を集める: `yd osm`（一度だけ）と `yd search <検索語>...`。一覧ページに複数の施設があれば、人が候補を追加する。
4. 公式ページを確かめる: 候補ごとに公式ページを探し、公式性、施設名、規約と robots.txt を確かめて、公式ページの対応に記録する（[data-model.md](data-model.md) の「人が書く記録」）。
5. 採否と同一性を記録する: 施設名を確かめた候補だけを採用できる（FR-003）。
6. 取得して取り出す: `yd fetch`、`yd extract --provider <提供元>`
7. 作業版を出す: `yd build work --provider <提供元> --output work.json`。`issues` を見て、座標・種別・競合の選択を記録し、繰り返す。
8. 完成版を出す: `yd build complete --provider <提供元> --output complete.json`
9. 出力を JSON Schema で確かめる:

   ```bash
   uvx check-jsonschema --schemafile data/schema/dataset.schema.json work.json complete.json
   ```

10. 評価する: 比較対象を記録し、`yd evaluate <版> --dataset work.json --output evaluation.json`

期待する結果:

- 8.が終了コード0で終わり、9.が成功する（SC-001、SC-002、FR-020）。
- 10.を2回実行すると、同じ結果になる（SC-005）。
- 10.の収録率が、同じ版を `--osm-category-only` 付きで評価したときの収録率を上回る（SC-004）。

## 3. LLM の比較（実装の初めに一度だけ）

LLM の提供元を選ぶ間だけの手順で、選んだあとは使わない（[contracts/cli.md](contracts/cli.md) の「LLM の選定の間だけのサブコマンド」）。[research.md](research.md) の4.のとおり、日本語の公式ページ20〜30件の正解を人が用意し、3つの提供元で取り出して比べる。

```bash
yd extract --provider groq
yd extract --provider anthropic
yd extract --provider deepinfra
yd compare-extract groq anthropic deepinfra
```

期待する結果: 提供元ごとの項目別の正解率と誤りの一覧が出る。結果を見て人が1つを選び、research.md の4.に選んだ理由を追記する。選んだあとは、2.の `--provider` を省いて実行する。
