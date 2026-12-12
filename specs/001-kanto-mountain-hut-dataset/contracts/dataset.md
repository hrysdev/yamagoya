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
      "sources": [
        {"url": "https://example.lg.jp/huts", "retrieved_at": "2027-04-01T09:00:00+09:00"},
        {"url": "https://www.env.go.jp/nature/list.pdf", "retrieved_at": "2027-03-20T10:00:00+09:00"},
        {"url": "https://hut.example.jp/", "retrieved_at": "2027-05-01T10:03:00+09:00"},
        {"url": "https://hut.example.jp/access", "retrieved_at": "2027-05-01T10:03:05+09:00"}
      ],
      "names": [{"name": "○○小屋", "url": "https://example.lg.jp/huts"}],
      "type": {"code": "staffed_hut", "url": "https://example.lg.jp/huts"},
      "prefectures": [{"name": "栃木県", "url": "https://example.lg.jp/huts"}],
      "mountain_area": {"name": "日光･那須", "url": "https://www.env.go.jp/nature/list.pdf"},
      "position": {"lat": 36.8, "lon": 139.1, "url": "https://hut.example.jp/access"},
      "closed_url": null,
      "official_site": "https://hut.example.jp/",
      "business_periods": [
        {
          "quote": "2027年の営業期間 6月下旬〜10月下旬（11月は天候により延長）、水曜定休",
          "url": "https://hut.example.jp/",
          "year_round": false,
          "periods": [{"start": {"year": 2027, "month": 6, "part": "late", "day": null}, "end": {"year": 2027, "month": 10, "part": "late", "day": null}}],
          "condition_ranges": [{"start": {"year": 2027, "month": 11, "part": "month", "day": null}, "end": {"year": 2027, "month": 11, "part": "month", "day": null}}],
          "closed_days": {"weekdays": ["wed"], "ranges": null, "complete": true}
        }
      ],
      "lodging": [{"quote": "1泊2食 12,000円", "url": "https://hut.example.jp/", "available": true}],
      "booking_urls": ["https://hut.example.jp/reserve"]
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
| `sources` | 配列（1件以上） | 施設の出典の一覧。1件は `url` と `retrieved_at`（取得した日時）を持つ。施設の値の `url` は、どれもこのどれかの `url` と同じ。同じ `url` は1件にまとめ、`retrieved_at` は最新の取得の日時にする。公式サイトの URL の取得が `失敗` か `対象外`（robots.txt が届かないかエラーを返した場合を含む）の施設では、`official_site` の `url` の `retrieved_at` は、人が公式サイトと確かめた日時にする（FR-013）。 |
| `names`、`prefectures` | 配列（1件以上） | 名前（1つ目が代表）と都県。1件は `name`（書かれたまま）と `url`。 |
| `type` | オブジェクト | 種別。`code`（コード）と `url`。 |
| `mountain_area` | オブジェクトか `null` | 山域。`name`（書かれたまま）と `url`。一覧に書かれたものだけを使い、公式サイトからは取らない。`null` なら取れなかった。 |
| `position` | オブジェクトか `null` | 位置。`lat`・`lon`（10進の度の数。度分秒で書かれた位置は10進の度に直したもの）と `url`。公式サイトに書かれていれば公式サイトのもの、なければ一覧のもの。`null` なら取れなかった。 |
| `closed_url` | 文字列か `null` | 休業と書かれた公式サイトのページの URL（[data-model.md](../data-model.md) の「休業の状態」）。休業でなければ `null`。 |
| `official_site` | 文字列 | 公式サイトの URL。出典は `sources` の同じ `url`。 |
| `business_periods`、`lodging` | 配列 | 構造解析で取り出した値。空なら取れなかった。 |
| `booking_urls` | 文字列の配列 | 予約のリンクの URL（`http` か `https`。予約の方法を案内するページへのリンクを含み、`mailto:`・`tel:` は含まない）。空なら取れなかった。 |

構造解析で取り出した値は、`quote`（ページの本文からそのまま写した部分。値の文はこれだけで、整形・編集しない）と `url`（`quote` があったページの URL）を持つ。`lodging` は `available`（泊まれるかの真偽値。管理人はいるが泊まれない営業小屋は `false`）を、`business_periods` は次も持つ。

- `periods`: 期間の配列。`start`・`end` は `month`（1〜12）、`year`（その端に適用される年が引用に書かれていれば数、なければ `null`。和暦で書かれていれば西暦に直した数。FR-010）、`part`（コード）、`day` を持つ。日が書かれていれば `part` は `day` で `day` は1〜31、そうでなければ `part` は `early`・`mid`・`late`・`month` で `day` は `null`。
- `year_round`: 通年で営業すると引用に書かれているか。期間が書かれず定休日（曜日の休み）だけが書かれていれば `true`。悪天候や臨時の休みからは `true` にしない。`true` なら `periods` は空。
- `condition_ranges`: 条件（天候しだいの延長など）が適用される範囲（`periods` と同じ形の配列）。条件がなければ空。範囲が書かれていない条件（天候の注記など）は持たない。
- `closed_days`: 休業日がなければ `null`。`weekdays` は曜日で表せる休業日のコードの配列（表せなければ空）、`ranges` は休業日が適用される範囲（`periods` と同じ形の配列）で、範囲が書かれていなければ `null`（期間全体に適用）、`complete` は `weekdays` が引用の休業日のすべてを表しているか（「水曜と祝日」なら `false`）。
- 値を構造で表せなければ、`year_round` を `false`、`periods` を空の配列にする。

`booking_urls` の URL は、`sources` にある公式サイトのページのどれかにある。HTML のページでは、`a` 要素の `href` をそのページの URL で解決したもののどれかと同じで、PDF のページでは、URL が本文にある（[data-model.md](../data-model.md) の「引用の照合」）。予約のリンクは、どのページで見つけたかを持たず、出典と時点は `sources` からたどる。

## `excluded.json`

収録しなかった施設の一覧 `excluded` と、見つけた施設の数 `found` を持つ（FR-001c）。`excluded` の1件は、`id`（施設 ID。公式サイトのない候補は `null`）、`candidate_ids`（まとまった候補の ID）、`sources`・`names`・`prefectures`（`dataset.json` と同じ形。使えない出典を除いたもの）、`reason`（コード）を持つ。

## `evaluation.json`

`evaluate` の出力。分母 `denominator`、収録数 `included`、収録率 `coverage`、漏れた施設の一覧 `missed`（`comparison_id`、`facility_id` か `null`）を持つ。`coverage` は `included / denominator`（分母が0なら `null`）。分母は、比較の一覧の比較 ID のうち `対象` のものの数（SC-001、[data-model.md](../data-model.md) の「比較の一覧」）。収録数は、そのうち施設 ID がデータセットに載っているもの。漏れた施設は、残り（施設 ID のないものを含む）。
