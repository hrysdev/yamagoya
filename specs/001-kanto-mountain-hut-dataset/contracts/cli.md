# Contract: コマンド

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

コマンドは `yamagoya-data` の1つで、サブコマンドで処理を選ぶ（Typer）。リポジトリのルートから `uv run --project data yamagoya-data <サブコマンド>` で実行する。`--help` で使い方を示す。

## 共通

| 環境変数 | 内容 |
|---|---|
| `YAMAGOYA_DATA_DIR` | 作業データの置き場所。既定は platformdirs の利用者のデータの置き場所（macOS では `~/Library/Application Support/yamagoya-map/`）。 |
| `GEMINI_API_KEY` | `extract` で使う。 |

| 終了コード | 意味 |
|---|---|
| 0 | 成功。 |
| 1 | 処理を止めた（記録の誤り、API の上限など）。理由を標準エラーに出す。 |
| 2 | 引数の誤り。 |

- 使う人の記録に必須の項目が欠けていれば、処理を始めずに、欠けている記録を一覧で示して終了コード1で止める。
- API キーは記録にも出力にも書かない。

## サブコマンド

### `import-env-list <PDF のパス>`

環境省の「山小屋等MAP」の一覧表（資料1）の PDF から、所在の県が関東の1都6県の行を候補として記録する。同じ名前・同じ都県の候補がすでにあれば、新しくは作らない。

### `fetch [--facility <施設 ID>]`

施設の公式サイトの URL を取得し、取得の記録に残す。規約の確認で取得か原文の保存が `可` でない URL と、robots.txt で禁じられた URL は取得せず、見送りとして記録する。確かめた robots.txt と規約の確認は、取得の記録に残す。同じホストへの取得は数秒おきにする。転送は、転送先の URL ごとに規約の確認と robots.txt を確かめてから追い、どちらかで使えなければ見送る（[data-model.md](../data-model.md) の「取得の記録」）。

### `extract [--facility <施設 ID>] [--model <モデル>]`

`build` が使う取得（使える URL の最新の成功した取得）のうち、まだ抽出の記録がないものから、FR-005 の値を取り出し、引用を照合して記録する（[data-model.md](../data-model.md) の「引用の照合」）。送る直前に、最後に本文を返した URL の今の規約の確認と、本文のハッシュを確かめ、LLM への送信が規約で `可` でない取得と、個人情報の確認が `載っている` 取得は送らず、見送りとして記録する。本文のハッシュに個人情報の確認がない取得は送らず、取得 ID・ハッシュ・原文の場所を一覧で示す（人が確かめて記録したあと、次の実行で送る）。既定のモデルは、無料枠のある Gemini の Flash-Lite 系の最新のもの（[research.md](../research.md) の4.）。API の上限（1分・1日）に当たったら、そこまでの結果を残して終了コード1で止め、次の実行で続きから再開する。

### `build [--output-dir <ディレクトリ>]`

記録からデータセット（JSON と CSV）と、収録しなかった施設の記録を出力する（形は [dataset.md](dataset.md)）。既定の出力先は作業データの置き場所の `output/`。使う取得に抽出の記録がそろっていなければ、出力せずに終了コード1で止める（[data-model.md](../data-model.md) の「値の決め方」）。

### `evaluate [--output <パス>]`

比較の一覧と最新のデータセットを照らし、収録率と漏れた施設の一覧を出力する（SC-001）。施設 ID も `対象外` も付いていない行があれば、終了コード1で止める（[dataset.md](dataset.md)）。

### `schema [--output-dir <ディレクトリ>]`

出力の JSON Schema を書き出す。既定は `data/schema/`。
