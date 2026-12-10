# Contract: 出力

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

JSON の形は `data/schema/` の JSON Schema で検証できる。キーと決まった値のコードは [data-model.md](../data-model.md) の「キーとコード」に従う。

## `dataset.json`

```json
{
  "schema_version": "1",
  "batch_started_at": "2027-05-01T10:00:00+09:00",
  "facilities": [
    {
      "id": "hut-0001",
      "names": [{"value": "○○小屋", "sources": [{"url": "https://example.lg.jp/huts", "kind": "government_list", "retrieved_at": "2027-04-01T09:00:00+09:00"}]}],
      "type": {"value": "staffed_hut", "sources": [{"url": "https://example.lg.jp/huts", "kind": "government_list", "retrieved_at": "2027-04-01T09:00:00+09:00"}]},
      "prefectures": [{"value": "栃木県", "sources": [{"url": "https://example.lg.jp/huts", "kind": "government_list", "retrieved_at": "2027-04-01T09:00:00+09:00"}]}],
      "mountain_areas": [{"value": "日光･那須", "sources": [{"url": "https://www.env.go.jp/nature/list.pdf", "kind": "government_list", "retrieved_at": "2027-03-20T10:00:00+09:00"}]}],
      "positions": [{"lat": 36.8, "lon": 139.1, "sources": [{"url": "https://hut.example.jp/access", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]}],
      "status": null,
      "business_period": [
        {
          "text": "2027年の営業期間 6月下旬〜10月下旬（11月は天候により延長）、水曜定休",
          "quote": "2027年の営業期間 6月下旬〜10月下旬（11月は天候により延長）、水曜定休",
          "year": 2027,
          "periods": [{"start": {"year": null, "month": 6, "part": "late", "day": null}, "end": {"year": null, "month": 10, "part": "late", "day": null}}],
          "condition": {"text": "11月は天候により延長", "ranges": [{"start": {"year": null, "month": 11, "part": "month", "day": null}, "end": {"year": null, "month": 11, "part": "month", "day": null}}]},
          "closed_days": {"weekdays": ["wed"], "text": "水曜定休", "ranges": null, "complete": true},
          "sources": [{"url": "https://hut.example.jp/", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]
        }
      ],
      "lodging": [{"text": "1泊2食 12,000円", "available": true, "quote": "1泊2食 12,000円", "year": null, "sources": [{"url": "https://hut.example.jp/", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]}],
      "reservation_required": [],
      "official_site": [{"text": "https://hut.example.jp/", "year": null, "sources": [{"url": "https://hut.example.jp/", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]}],
      "booking_links": [{"text": "Web予約", "url": "https://hut.example.jp/reserve", "quote": "Web予約", "year": null, "sources": [{"url": "https://hut.example.jp/", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]}]
    }
  ]
}
```

| キー | 型 | 内容 |
|---|---|---|
| `schema_version` | 文字列 | 出力の形の版。 |
| `batch_started_at` | 日時 | データセットを作ったバッチを始めた日時。 |
| `facilities[]` | 配列 | 収録する施設。 |
| `id` | 文字列 | 施設 ID（記録の `facility_id`）。 |
| `names`、`prefectures` | 出典付きの値の配列（1件以上） | 名前（1つ目が代表）と都県。 |
| `type` | 出典付きの値 | 種別のコード。 |
| `mountain_areas` | 出典付きの値の配列 | 候補の `mountain_area`。空なら取れなかった。 |
| `positions` | 配列 | `lat`・`lon`（10進の度の数）と `sources`。候補の `position`（環境省の一覧表）と、公式サイトの構造解析で取った位置。空なら取れなかった。 |
| `status` | 出典付きの値 | 休業のコード（`temporarily_closed`）。出典は、休業と書かれた公式サイトのページ（[data-model.md](../data-model.md) の「休業の状態」）。休業でなければ `null`。 |
| FR-005 の項目 | 取り出した値の配列 | 空なら取れなかった。 |

取り出した値は、`text`（値）、`year`（数か `null`、FR-010）、`sources`（値のページとその取得の日時）を持ち、構造解析で得た値は `quote` を持つ（`official_site` は公式サイトの URL から作るので持たない）。`booking_links` は `url` を、`reservation_required` は `required`（予約が要るかの真偽値）を、`lodging` は `available`（泊まれるかの真偽値）を、`business_period` は次も持つ。

- `periods`: 期間の配列。`start`・`end` は `month`（1〜12）、`year`（その端に年が書かれていれば数、なければ `null`）、`part`（コード）、`day` を持つ。日が書かれていれば `part` は `day` で `day` は1〜31、そうでなければ `part` は `early`・`mid`・`late`・`month` で `day` は `null`。
- `condition`: 条件がなければ `null`。`text` は条件の値、`ranges` は適用される範囲（`periods` と同じ形の配列）で、範囲が書かれていなければ `null`。
- `closed_days`: 休業日がなければ `null`。`weekdays` は曜日で表せる休業日のコードの配列（表せなければ空）、`text` は休業日の値、`ranges` は休業日が適用される範囲（`periods` と同じ形の配列）で、範囲が書かれていなければ `null`（期間全体に適用）、`complete` は `weekdays` が休業日の値のすべてを表しているか（「水曜と祝日」なら `false`）。
- 値を構造で表せなければ、`periods` を空の配列にする。

## `excluded.json`

収録しなかった施設の一覧 `excluded`（`id`（施設 ID。公式サイトのない候補は `null`）、`candidate_ids`（まとまった候補の ID）、`names` と `prefectures`（出典付きの値の配列。使えない出典を除いたもの）、`reason`（コード））と、見つけた施設の数 `found`、理由ごとの件数と割合 `by_reason`（`reason`、`count`、`ratio` = `count / found`）を持つ（FR-001c）。`by_reason` は、件数が0の理由も含めて3つの理由をすべて持ち、`found` が0なら `ratio` は `null`。

## `evaluation.json`

`evaluate` の出力。分母 `denominator`、収録数 `included`、収録率 `coverage`、漏れた施設の一覧 `missed`（`comparison_id`、`facility_id` か `null`）を持つ。`coverage` は `included / denominator`（分母が0なら `null`）。分母は、比較の一覧の比較 ID のうち `対象` のものの数（SC-001、[data-model.md](../data-model.md) の「比較の一覧」）。収録数は、そのうち施設 ID がデータセットに載っているもの。漏れた施設は、残り（施設 ID のないものを含む）。
