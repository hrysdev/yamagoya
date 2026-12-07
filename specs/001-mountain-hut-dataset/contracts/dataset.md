# Contract: データセットの出力

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

`build work` と `build complete` が出力する JSON の形。JSON Schema（Draft 2020-12）は、この形を表すモデルから `schema` で生成し、`data/schema/` にコミットする。出力は、生成した JSON Schema に適合しなければならない（FR-020）。

## 最上位

```json
{
  "schema_version": "1.0.0",
  "edition": "work",
  "generated_at": "2026-12-06T10:00:00+09:00",
  "facilities": [],
  "issues": {}
}
```

| 項目 | 型 | 内容 |
|---|---|---|
| `schema_version` | 文字列 | この契約の版。セマンティックバージョニング。 |
| `edition` | `"work"` か `"complete"` | 作業版か完成版か。 |
| `generated_at` | 日時 | データセットの生成日時（FR-020）。 |
| `facilities` | 施設の配列 | 施設 ID の順。 |
| `issues` | 問題の一覧 | 作業版だけに付ける（FR-018）。完成版には付けない。 |

## 施設

```json
{
  "id": "hut-0001",
  "names": [{ "value": "〇〇小屋", "sources": [{ "url": "https://example.jp/", "retrieved_at": "2026-12-06T10:00:00+09:00" }], "value_ids": ["fetch-12/groq/1"], "conflict": null }],
  "coordinate": { "lat": 35.0, "lon": 139.0, "source": "osm", "url": "https://www.openstreetmap.org/node/1", "retrieved_at": "2026-12-06T10:00:00+09:00" },
  "addresses": [],
  "prefecture": null,
  "category": { "id": "hut", "name": "有人の小屋" },
  "official_urls": ["https://example.jp/"],
  "accommodation": [],
  "elevation": [],
  "business_periods": [],
  "fees": [],
  "contacts": [],
  "equipment": [],
  "reservation_urls": []
}
```

| 項目 | 型 | 内容 |
|---|---|---|
| `id` | 文字列 | 施設 ID。 |
| `names` | 出典付きの値の配列 | 表示名。 |
| `coordinate` | 座標か `null` | `null` は座標が取れていない。 |
| `addresses` | 出典付きの値の配列 | 住所（原文の表記）。 |
| `prefecture` | 文字列か `null` | 所在する都県。`null` は未確定（市区町村まで分かる住所がないか、住所の競合が残っている）。 |
| `category` | 種別か `null` | `null` は未分類。 |
| `official_urls` | URL の配列 | 公式ページの対応で「公式サイトとして出す」としたページ（FR-007）。 |
| `accommodation`・`elevation`・`contacts`・`reservation_urls` | 出典付きの値の配列 | 宿泊の可否・標高・連絡先・予約先のリンク（FR-009、FR-012）。 |
| `business_periods` | 出典付きの値の配列 | 営業期間。値ごとに `year` と `period` を持てる（FR-010）。 |
| `fees` | 出典付きの値の配列 | 料金。値ごとに `plan`・`unit`・`year`・`period` を持てる（FR-011）。 |
| `equipment` | 出典付きの値の配列 | 設備。値ごとに `name`（原文の設備名）を持つ。 |

### 出典付きの値

```json
{
  "value": "8,000円",
  "plan": "素泊まり",
  "unit": "1人1泊",
  "period": "7〜8月",
  "sources": [{ "url": "https://example.jp/price", "retrieved_at": "2026-12-06T10:00:00+09:00" }],
  "value_ids": ["fetch-12/groq/3"],
  "conflict": null
}
```

| 項目 | 型 | 内容 |
|---|---|---|
| `value` | 文字列 | 原文の値（constitution II）。 |
| `year`・`period`・`plan`・`unit`・`name` | 文字列 | 項目によって付く。原文の表記のまま。書かれていなければ付けない。 |
| `sources` | 出典の配列 | 1つ以上。値・適用年・適用期間・プラン・単位・設備名の比較用のキーがすべて一致した値は、すべての出典を付けて1つにまとめる（[data-model.md](../data-model.md) の「施設の値の決め方」5.）。 |
| `value_ids` | 文字列の配列 | まとめた値の値 ID。人が競合の選択を記録するときに、この ID を写す。 |
| `conflict` | 文字列か `null` | 必須。人の確認が必要な競合の組の識別子（`<施設 ID>/<項目>/<連番>`）。作業版で、選択が有効でない組の値に付ける。それ以外と完成版では `null`。 |

### 欠損と「なし」

- 値の配列が空 `[]` なのは、値が取れていないこと（欠損値。FR-014）。
- 「なし」と明示された値は、原文の値として配列に入る（例: `equipment` に `{"name": "水場", "value": "なし", ...}`）。
- 掲載なし・取得失敗・規約の確認で見送った、の区別は、出力ではなく取得の記録と抽出の記録で持つ（FR-014）。

### 座標

| 項目 | 型 | 内容 |
|---|---|---|
| `lat`・`lon` | 数値 | 10進の度。 |
| `source` | `"osm"` か `"gsi"` | OpenStreetMap か地理院地図（FR-007a）。 |
| `url` | 文字列 | `osm` なら OSM の要素の URL、`gsi` なら `https://maps.gsi.go.jp/`。 |
| `retrieved_at` | 日時 | `osm` なら取得日時、`gsi` なら記録した日時。 |
| `basis` | 文字列 | `gsi` のときだけ。記録の根拠。 |

## 問題の一覧（作業版だけ）

```json
{
  "missing_name": ["hut-0003"],
  "missing_address": [],
  "missing_coordinate": [],
  "unclassified": [],
  "conflicts": [{ "facility_id": "hut-0002", "field": "fees", "conflict": "hut-0002/fees/1" }],
  "counts": { "missing_name": 1, "missing_address": 0, "missing_coordinate": 0, "unclassified": 0, "conflicts": 1 }
}
```

- 各一覧は施設 ID の順で、件数を `counts` に出す（FR-018）。
- 完成版の生成を止めたときは、出力せずに、この一覧と同じ内容を標準エラーに出す（FR-019）。

## 完成版の条件

完成版は、`issues` のどの一覧も空のとき、つまり [data-model.md](../data-model.md) の「状態」でどの施設も「そろっている」ときだけ生成する。完成版では、すべての施設で `names`・`addresses` が1つ以上、`coordinate`・`prefecture`・`category` が `null` でなく、どの値の `conflict` も `null` である（SC-001）。
