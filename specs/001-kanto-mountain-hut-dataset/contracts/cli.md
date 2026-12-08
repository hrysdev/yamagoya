# Contract: コマンド

**Feature**: [../spec.md](../spec.md) | **Data model**: [../data-model.md](../data-model.md)

`uv run --project data yamagoya-data <サブコマンド>` で実行する。

| 環境変数 | 内容 |
|---|---|
| `YAMAGOYA_DATA_DIR` | 作業データの置き場所。既定は platformdirs の利用者のデータの置き場所。 |
| `GEMINI_API_KEY` | `extract` で使う。記録にも出力にも書かない。 |

終了コードは、0 が成功、1 が処理を止めた（記録の不足、API の上限など。理由を標準エラーに出す）、2 が引数の誤り。

| サブコマンド | 内容 |
|---|---|
| `import-moe-list <PDF> --url <URL> --retrieved-at <日時>` | 環境省の一覧表の関東の行を、1行ごとに候補にする。候補の出典は、PDF の URL（種類は `自治体・国の一覧`）と取得日時にする。URL のサイトの出典の規約の確認がないか、取得・保存が `可` で robots.txt が許すとされていなければ止まる。取り込み済みの行は飛ばす。 |
| `fetch [--facility <ID>]` | 公式サイトを取得する。使えない URL と転送先は見送る（[data-model.md](../data-model.md) の「取得の記録」）。同じホストへは数秒おきに取得する。 |
| `extract [--facility <ID>] [--model <モデル>]` | `build` が使う取得から値を取り出し、引用を照合する。LLM に送れない取得は見送りとして記録し、送れるが個人の氏名を確かめていない取得は一覧で示す。API の上限で止まったら、次の実行で続きから再開する。 |
| `build [--output-dir <DIR>]` | データセットと収録しなかった施設の記録を出力する。既定の出力先は作業データの置き場所の `output/`（[dataset.md](dataset.md)）。取得や抽出がそろっていなければ止まる。 |
| `evaluate [--dataset-dir <DIR>] [--output <PATH>]` | 比較の一覧と `<DIR>/dataset.json`（既定は `build` の既定の出力先）で収録率を出す（SC-001）。収録数は、その `dataset.json` に施設 ID が載っているかで数える。既定の出力先は `<DIR>/evaluation.json`。`対象` なのに施設 ID も公式サイトの確認もない比較 ID があれば止まる（[data-model.md](../data-model.md) の「比較の一覧」）。 |
| `schema [--output-dir <DIR>]` | 出力の JSON Schema を書き出す。既定は `data/schema/`。 |
