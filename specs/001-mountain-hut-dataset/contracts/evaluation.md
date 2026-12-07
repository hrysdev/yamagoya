# Contract: 評価結果の出力

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

`evaluate` が出力する JSON の形。施設データとは別のファイルに出す（US2-5）。JSON Schema は `schema` で生成し、`data/schema/` にコミットする。

評価の入力は、比較対象の版と、`build work` で出力した作業版のファイルに固定する。`--osm-category-only` のときは、候補と採否の記録も入力にする。同じ入力からは、同じ出力になる（SC-005）。このため、評価結果には実行した日時を入れない。

```json
{
  "schema_version": "1.0.0",
  "dataset_generated_at": "2026-12-06T10:00:00+09:00",
  "target": { "version": "2026-12", "retrieved_on": "2026-12-01", "prefectures": ["東京都"], "categories": ["避難小屋"] },
  "overall": { "total": 10, "covered": 8, "rate": 0.8 },
  "by_prefecture": [{ "prefecture": "東京都", "total": 10, "covered": 8, "rate": 0.8 }],
  "by_category": [{ "category": "避難小屋", "total": 10, "covered": 8, "rate": 0.8 }],
  "missing": [{ "target_id": "t-0003", "name": "〇〇避難小屋", "prefecture": "東京都", "category": "避難小屋", "url": "https://example.jp/list" }],
  "unverified": [{ "kind": "prefecture", "value": "千葉県" }]
}
```

| 項目 | 内容 |
|---|---|
| `dataset_generated_at` | 入力にした作業版の `generated_at`。どのデータセットを評価したかを示す。 |
| `target` | 比較対象の版・取得日・対象範囲（FR-021）。 |
| `overall` | 全体の件数（重複を1件に数えた比較対象の施設数）、データセットの施設と対応した件数、収録率（`covered / total`）。全体が0件なら `rate` は `null`。 |
| `by_prefecture`・`by_category` | 都県ごと・区分ごとの内訳。区分は比較対象の側の区分（FR-021）。件数が0件のものは、ここに出さず `unverified` に出す。 |
| `missing` | 比較対象にあってデータセットにない施設。比較対象の名前・都県・区分・出典 URL を出す。 |
| `unverified` | 検証できていない範囲（US2-3）。次の2種類。`kind` は `prefecture` か `category`。 |

`unverified` に出すもの:

- 関東の1都6県のうち、比較対象の対象範囲にない都県と、対象範囲にあって件数が0件の都県。
- 比較対象の対象範囲にある区分のうち、件数が0件の区分。

## 数え方

- 重複の判定で同じ施設とした比較対象は、全体でも区分ごとでも1件とし、判定で決めた区分に数える（US2-4）。組の中で ID が最も小さいものを代表とし、都県と `missing` の名前・出典 URL は代表のものを使う。組のどれかがデータセットの施設と対応していれば、組を対応したとする。
- 比較対象とデータセットの施設の対応は、人が記録した対応だけを使う（FR-021）。対応先の施設が入力の作業版にないものは、対応していないものとして数える。
- 収録率は小数で出し、丸めない。
- 都県は全国地方公共団体コードの順、区分は名前の順に並べる。`missing` は比較対象の ID の順に並べる。
