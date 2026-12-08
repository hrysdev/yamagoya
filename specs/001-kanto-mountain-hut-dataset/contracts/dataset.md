# Contract: 出力

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

JSON の形は `data/schema/` の JSON Schema で検証できる。キーと決まった値のコードは [data-model.md](../data-model.md) の「キーとコード」に従う。

## `dataset.json`

```json
{
  "schema_version": "1",
  "generated_at": "2027-05-01T10:00:00+09:00",
  "facilities": [
    {
      "id": "hut-0001",
      "names": [{"value": "○○小屋", "sources": [{"url": "https://example.lg.jp/huts", "kind": "government_list", "retrieved_at": "2027-04-01T09:00:00+09:00"}]}],
      "type": {"value": "staffed_hut", "sources": [{"url": "https://example.lg.jp/huts", "kind": "government_list", "retrieved_at": "2027-04-01T09:00:00+09:00"}]},
      "prefectures": [{"value": "栃木県", "sources": [{"url": "https://example.lg.jp/huts", "kind": "government_list", "retrieved_at": "2027-04-01T09:00:00+09:00"}]}],
      "mountain_areas": [{"value": "日光･那須", "sources": [{"url": "https://www.env.go.jp/nature/list.pdf", "kind": "government_list", "retrieved_at": "2027-03-20T10:00:00+09:00"}]}],
      "positions": [{"lat": 36.8, "lon": 139.1, "sources": [{"url": "https://maps.gsi.go.jp/", "kind": "government_map", "retrieved_at": "2027-04-02T09:00:00+09:00"}]}],
      "status_tags": [],
      "business_period": [
        {
          "state": "value",
          "text": "2027年の営業期間 6月下旬〜10月下旬（11月は天候により延長）、水曜定休",
          "quote": "2027年の営業期間 6月下旬〜10月下旬（11月は天候により延長）、水曜定休",
          "year": 2027,
          "periods": [{"start": {"year": null, "month": 6, "part": "late", "day": null}, "end": {"year": null, "month": 10, "part": "late", "day": null}}],
          "condition": {"text": "11月は天候により延長", "ranges": [{"start": {"year": null, "month": 11, "part": "month", "day": null}, "end": {"year": null, "month": 11, "part": "month", "day": null}}]},
          "closed_days": {"weekdays": ["wed"], "text": "水曜定休", "ranges": null, "complete": true},
          "sources": [{"url": "https://hut.example.jp/", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]
        }
      ],
      "lodging": [{"state": "value", "text": "1泊2食 12,000円", "quote": "1泊2食 12,000円", "year": null, "sources": [{"url": "https://hut.example.jp/", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]}],
      "reservation_required": [],
      "official_site": [{"state": "value", "text": "https://hut.example.jp/", "year": null, "sources": [{"url": "https://hut.example.jp/", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]}],
      "booking_links": [{"state": "value", "text": "Web予約", "url": "https://hut.example.jp/reserve", "quote": "Web予約", "year": null, "sources": [{"url": "https://hut.example.jp/", "kind": "official_site", "retrieved_at": "2027-04-10T09:00:00+09:00"}]}]
    }
  ]
}
```

| キー | 型 | 内容 |
|---|---|---|
| `schema_version` | 文字列 | 出力の形の版。 |
| `generated_at` | 日時 | `build` した日時。 |
| `facilities[]` | 配列 | 収録する施設。 |
| `id` | 文字列 | 施設 ID（記録の `facility_id`）。 |
| `names`、`prefectures` | 出典付きの値の配列（1件以上） | 名前（1つ目が代表）と都県。 |
| `type` | 出典付きの値 | 種別のコード。 |
| `mountain_areas` | 出典付きの値の配列 | 候補の `mountain_area`。空なら取れなかった。 |
| `positions` | 配列 | `lat`・`lon`（数）と `sources`。空なら取れなかった。 |
| `status_tags` | 出典付きの値の配列 | 記録の `status`（休業・廃業のコード）。なければ空。 |
| FR-005 の項目 | 抽出した値の配列 | 空なら取れなかった。 |

抽出した値は、`state`（コード）、`text`（原文）、`year`（数か `null`、FR-010）、`sources` を持ち、引用で裏づけた値は `quote` を持つ（`official_site` は使える URL から作るので持たない）。`booking_links` は `url`（`explicit_none` なら `null`）を、`business_period` は次も持つ。

- `periods`: 期間の配列。`start`・`end` は `month`（1〜12）、`year`（その端に年が書かれていれば数、なければ `null`）、`part`（コード）、`day` を持つ。日が書かれていれば `part` は `day` で `day` は1〜31、そうでなければ `part` は `early`・`mid`・`late`・`month` で `day` は `null`。
- `condition`: 条件がなければ `null`。`text` は原文、`ranges` は適用される範囲（`periods` と同じ形の配列）で、範囲が書かれていなければ `null`。
- `closed_days`: 休業日がなければ `null`。`weekdays` は曜日で表せる休業日のコードの配列（表せなければ空）、`text` は原文、`ranges` は休業日が適用される範囲（`periods` と同じ形の配列）で、範囲が書かれていなければ `null`（期間全体に適用）、`complete` は `weekdays` が原文の休業日のすべてを表しているか（「水曜と祝日」なら `false`）。
- 構造が照合できなかった値は、`periods` を空の配列、`condition` と `closed_days` を `null` にする。

## `dataset.csv`

1施設1行で、`facilities` の施設の各キーを列にする。`id` の列は値だけを持ち、ほかのキーは値の列（キーと同じ名前）と出典の列（`<キー>_sources`）を持つ。`schema_version` と `generated_at` は CSV に含めない。

| 値 | セルに書くもの |
|---|---|
| 出典付きの値 | `value`（コードはそのまま） |
| `positions` | `<lat>,<lon>` |
| 抽出した値 | `year` があれば `[<year>] ` を前に付けた `text`。`booking_links` は `url` があれば後ろに ` <url>` を付ける。`state` が `explicit_none` なら `なし（明示）: ` を前に付ける。 |

値が複数あれば ` / ` でつなぐ。出典の列は、値ごとに出典を `URL（取得日時）` の形で `、` でつなぎ、値の列と同じ順に ` / ` でつなぐ。取れなかった項目は空にする。

## `excluded.json`

収録しなかった施設の一覧 `excluded`（`id`、`names` と `prefectures`（出典付きの値の配列。使えない出典を除いたもの）、`reason`（コード））と、見つけた施設の数 `found`、理由ごとの件数と割合 `by_reason`（`reason`、`count`、`ratio` = `count / found`）を持つ（FR-001c）。`by_reason` は、件数が0の理由も含めて3つの理由をすべて持ち、`found` が0なら `ratio` は `null`。

## `evaluation.json`

`evaluate` の出力。分母 `denominator`、収録数 `included`、収録率 `coverage`、漏れた施設の一覧 `missed`（`comparison_id`、`facility_id` か `null`）を持つ。`coverage` は `included / denominator`（分母が0なら `null`）。分母は、比較の一覧の比較 ID のうち、使える出典を持つ行があり、施設 ID があればその施設が、なければ使える行の都県が関東のままで（[data-model.md](../data-model.md) の「比較の一覧」）、`対象` で、公式サイトが使え（施設 ID があれば施設に使える URL があるか、なければ比較の一覧の公式サイトの確認が `使える` か）、公式に確かめた廃業がない（施設 ID があれば施設の `廃業` のタグも見る）ものの数（SC-001）。施設の収録の判定のうち「廃業の根拠が得られない」は分母に影響しない。収録数は、そのうち施設 ID がデータセットに載っているもの。漏れた施設は、残り（施設 ID のないものを含む）。
