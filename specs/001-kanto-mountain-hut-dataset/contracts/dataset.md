# Contract: 出力

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

JSON の形は `data/schema/` の JSON Schema で検証できる。

## `dataset.json`

```json
{
  "schema_version": "1",
  "generated_at": "2027-05-01T10:00:00+09:00",
  "facilities": [
    {
      "id": "hut-0001",
      "names": [{"value": "○○小屋", "sources": [{"url": "...", "kind": "自治体・国の一覧", "retrieved_at": "..."}]}],
      "type": {"value": "営業小屋", "sources": [...]},
      "prefectures": [{"value": "栃木県", "sources": [...]}],
      "mountain_areas": [{"value": "日光･那須", "sources": [...]}],
      "positions": [{"lat": 36.8, "lon": 139.1, "sources": [...]}],
      "status_tags": [],
      "business_period": [
        {
          "state": "値あり",
          "text": "2027年の営業期間 6月下旬〜10月下旬",
          "quote": "2027年の営業期間 6月下旬〜10月下旬",
          "year": 2027,
          "periods": [{"start": {"month": 6, "part": "下旬"}, "end": {"month": 10, "part": "下旬"}}],
          "condition": null,
          "closed_days": null,
          "sources": [...]
        }
      ],
      "lodging": [{"state": "値あり", "text": "1泊2食 12,000円", "quote": "...", "year": null, "sources": [...]}],
      "reservation_required": [],
      "official_site": [{"state": "値あり", "text": "https://...", "year": null, "sources": [...]}],
      "booking_links": [{"state": "値あり", "text": "Web予約", "url": "https://...", "quote": "...", "year": null, "sources": [...]}]
    }
  ]
}
```

- FR-005 の項目は値の配列で、値ごとに `state`、出典、`year`（適用される年。書かれていなければ `null`、FR-010）を持つ。空の配列は `取れなかった`。
- `mountain_areas` と `positions` も、空なら取れなかった。
- 期間の `part` は `上旬`・`中旬`・`下旬`・`月`、日が書かれていれば `day`。

## `dataset.csv`

1施設1行で、JSON の各項目について、値の列と出典の列を持つ。出典の列は、値ごとに出典を `URL（取得日時）` の形で `、` でつなぐ。値が複数あれば、2つの列で同じ順に ` / ` でつなぐ。取れなかった項目は空にする。

## `excluded.json`

収録しなかった施設の一覧（施設 ID、名前、理由、出典）と、見つけた施設の数（`found`）、理由ごとの件数と割合（`count / found`）を持つ（FR-001c）。

## `evaluation.json`

`evaluate` の出力。分母、収録数、収録率、漏れた施設の一覧を持つ。分母は、比較の一覧で施設 ID が付いた施設（重複は1件）から、`廃業` のタグを持つ施設と、「公式サイトがない」「公式サイトが規約で使えない」施設を除いた数（SC-001）。
