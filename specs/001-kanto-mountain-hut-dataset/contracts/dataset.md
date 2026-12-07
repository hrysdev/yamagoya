# Contract: 出力

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

`build` は次の3つを出力する。JSON の形は `data/schema/` の JSON Schema で検証できる。

## `dataset.json`

```json
{
  "schema_version": "1",
  "generated_at": "2027-05-01T10:00:00+09:00",
  "facilities": [
    {
      "id": "hut-0001",
      "names": [{"value": "○○小屋", "sources": [{"url": "...", "kind": "自治体・国の一覧", "retrieved_at": "..."}]}, {"value": "○○山荘", "sources": [...]}],
      "type": {"value": "営業小屋", "sources": [{"url": "...", "kind": "施設の公式サイト", "retrieved_at": "..."}]},
      "prefectures": [{"value": "群馬県", "sources": [...]}],
      "positions": [{"lat": 36.8, "lon": 139.1, "sources": [...]}],
      "status_tags": [{"value": "休業", "sources": [...]}],
      "business_period": [
        {
          "state": "値あり",
          "text": "6月下旬〜10月下旬",
          "periods": [{"start": {"month": 6, "part": "下旬"}, "end": {"month": 10, "part": "下旬"}}],
          "year": 2027,
          "condition": null,
          "closed_days": null,
          "quote": "2027年の営業期間 6月下旬〜10月下旬",
          "sources": [...]
        }
      ],
      "lodging": [{"state": "値あり", "text": "1泊2食 12,000円", "quote": "...", "sources": [...]}],
      "reservation_required": [],
      "contact": [{"state": "値あり", "text": "...", "quote": "...", "sources": [...]}],
      "official_site": [{"state": "値あり", "text": "https://...", "sources": [{"url": "https://...", "kind": "施設の公式サイト", "retrieved_at": "..."}]}],
      "booking_links": [
        {"state": "値あり", "text": "Web予約", "url": "https://...", "quote": "...", "sources": [...]},
        {"state": "なし（明示）", "text": "予約は電話のみ", "quote": "...", "sources": [...]}
      ]
    }
  ]
}
```

- FR-005 の各項目は値の配列で、値ごとに `state`（`値あり` か `なし（明示）`）と出典を持つ。配列が空なら、その項目は取れなかった（FR-007、FR-008）。
- 値が2つ以上あるのは、同じ出典に複数の値が載っているときと、出典どうしで値が食い違うとき（FR-009）。
- `official_site` は施設の記録から作り、`retrieved_at` は公式サイトと確かめた日時である（[data-model.md](../data-model.md) の「値の決め方」）。
- `positions` が空なら、位置は取れなかった。
- 営業期間の `part` は `上旬`・`中旬`・`下旬`・`月`（日が書かれていない）か、日が書かれていれば `day`。

## `dataset.csv`

1施設1行。列は、施設 ID、名前、種別、都県、緯度、経度、休業・廃業、営業期間、宿泊、予約の要否、連絡先、公式サイト、予約リンクと、各項目の出典の URL。値が2つ以上ある項目は、` / ` でつないで1つのセルに入れる。取れなかった項目は空のセルにし、`なし（明示）` は原文を入れる。

## `excluded.json`

収録しなかった施設の記録（FR-001c）。

```json
{
  "generated_at": "...",
  "found": 132,
  "excluded": [
    {"facility_id": "hut-0042", "names": ["△△避難小屋"], "reason": "公式サイトがない", "sources": [...]}
  ],
  "by_reason": [
    {"reason": "公式サイトがない", "count": 30, "share": 0.227},
    {"reason": "公式サイトが規約で使えない", "count": 5, "share": 0.038},
    {"reason": "廃業の根拠が得られない", "count": 1, "share": 0.008}
  ]
}
```

`found` は、関東の営業小屋・避難小屋として記録した施設の数（重複をまとめたあと）。`share` は `count / found`。

## `evaluation.json`（`evaluate` の出力）

```json
{
  "dataset_generated_at": "...",
  "denominator": 95,
  "included": 90,
  "rate": 0.947,
  "missing": [{"name": "...", "prefecture": "...", "source": "..."}]
}
```

`denominator` は、比較の一覧のうち施設 ID が付いた施設（重複は1件）から、`廃業` のタグを持つ施設（タグの出典は FR-007b の出典なので、公式に確かめた廃業に当たる）と、収録するかの判定で「公式サイトがない」か「公式サイトが規約で使えない」になった施設を除いた数。`included` は、そのうちデータセットに載っている数。`missing` は、そのうちデータセットに載っていない施設。

比較の一覧に、施設 ID も `対象外` も付いていない行があれば、収録率を出さずに、その行を一覧で示して終了コード1で止める。公式サイトを確かめていない施設が残ったまま、SC-001 を判定しないためである。
