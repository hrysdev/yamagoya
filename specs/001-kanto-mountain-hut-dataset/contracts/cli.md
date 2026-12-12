# Contract: コマンド

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

`uv run --project data yamagoya-data <サブコマンド>` で実行する。

| 環境変数 | 内容 |
|---|---|
| `YAMAGOYA_DATA_DIR` | 作業データの置き場所。既定は platformdirs の利用者のデータの置き場所。 |
| `CLOUDFLARE_ACCOUNT_ID` | Workers AI のアカウント ID。`import-list` と `build` の構造解析で使う。記録にもログにも出力にも書かない。 |
| `CLOUDFLARE_API_TOKEN` | Workers AI を使える API トークン。`import-list` と `build` の構造解析で使う。記録にもログにも出力にも書かない。 |

サブコマンドは、作業データの置き場所の次のパスで記録と原文を読み書きする。人が書く記録は、人がこのパスに置く。記録の形は [data-model.md](../data-model.md) に従う。

| 記録 | 置き場所からのパス |
|---|---|
| 出典の規約の確認 | `records/source_terms_checks.yaml` |
| 候補 | `records/candidates.yaml` |
| 施設 | `records/facilities.yaml` |
| 比較の一覧 | `records/comparison_list.yaml` |
| 取得の記録 | `runs/<バッチ ID>/fetches.jsonl` |
| 構造解析の記録 | `runs/<バッチ ID>/analyses.jsonl` |
| 取得した原文 | `runs/<バッチ ID>/raw/<取得 ID>.<拡張子>` |

終了コードは、0 が成功、1 が処理を止めた（記録の不足、API の上限、一覧の取得の失敗など。理由を標準エラーに出す。`build` は公式サイトの取得の `失敗` と `対象外`、構造解析の `失敗` では止まらない）、2 が引数の誤り。

| サブコマンド | 内容 |
|---|---|
| `import-list --url <URL> [--model <モデル>] [--rpm <回数>]` | 一覧（環境省の一覧表か都県・市町村の一覧）の URL（HTML か PDF）を取得し、HTML なら1回、PDF ならそのページごとに構造解析して、施設ごとに候補にする（[data-model.md](../data-model.md) の「候補」）。同じ URL で同じハッシュのページを取り込み済みなら、LLM に送らずに終える。ハッシュが違えば、その URL から作った候補を捨て、新しい候補に置き換える（候補 ID と人が書き加えた公式サイトの URL の引き継ぎは [data-model.md](../data-model.md) の「候補」）。`--model` と `--rpm` は `build` と同じ。 |
| `build [--resume] [--model <モデル>] [--rpm <回数>] [--output-dir <DIR>]` | 1回のバッチで、公式サイトの取得、構造解析、出力を通す（[data-model.md](../data-model.md) の「バッチ」）。`--model` の既定は `@cf/google/gemma-4-26b-a4b-it`。`--rpm` は LLM への1分あたりの要求の上限で、既定は Workers AI のテキスト生成の1分あたりの上限（[research.md](../research.md) の3.）。データセットと収録しなかった施設の記録を、既定では作業データの置き場所の `output/` に出力する（[dataset.md](dataset.md)）。無料枠の1日の上限で止まったら、上限が戻った（00:00 UTC）あとに `--resume` で最後のバッチを続きから再開する。再開するバッチがなければ止まる。 |
| `evaluate [--dataset-dir <DIR>] [--output <PATH>]` | 比較の一覧と `<DIR>/dataset.json`（既定は `build` の既定の出力先）で収録率を出す（SC-001）。収録数は、その `dataset.json` に施設 ID が載っているかで数える。既定の出力先は `<DIR>/evaluation.json`。比較の一覧の行の出典に規約の確認がなければ止まる（[data-model.md](../data-model.md) の「比較の一覧」）。 |
| `schema [--output-dir <DIR>]` | 出力の JSON Schema を書き出す。既定は `data/schema/`。 |

`import-list` は、取得の前に、URL のサイトの出典の規約の確認が `使える` で、robots.txt が URL の取得を許すかを確かめ、どちらかでなければ止まる。転送は、URL と同じサイトの中で robots.txt が許すときだけ追い、取得が `成功` でなければ止まる。LLM の要求が構造解析の記録の `失敗` に当たれば（[data-model.md](../data-model.md) の「構造解析の記録」）、候補を書かずに止まる。取り込み直したページから候補が1件も得られなければ、前の候補を置き換えずに止まる。候補の出典は、一覧の URL と取得した日時にする。
