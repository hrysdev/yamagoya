# Implementation Plan: 関東の山小屋データセット

**Branch**: `spec/001-mountain-hut-dataset-plan` | **Date**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-mountain-hut-dataset/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

関東の1都6県の山小屋を、座標を除いて公式ページだけを値の出典とする JSON のデータセットにし、その JSON Schema と収録率の評価を出す。Python の CLI で、OpenStreetMap から一度だけ候補を集め、Tavily の検索で補い、人が採否と公式ページを記録する。公式ページは規約と robots.txt を確かめてから取得し、構造化出力に対応した LLM で原文の引用付きの値を取り出す。競合は人が選び、作業版と完成版を出力する。技術の選定の根拠は [research.md](research.md) にある。

## Technical Context

**Language/Version**: Python 3.13（mise で固定）

**Primary Dependencies**: pydantic v2、jsonschema、httpx、trafilatura、PyYAML、openpyxl。dev 依存は ruff、mypy、pytest。外部サービスは Overpass API、Tavily Search API、LLM（Groq・Anthropic・DeepInfra から実装の初めに比べて選ぶ。[research.md](research.md) の4.）。

**Storage**: リポジトリの外の作業データの保存先（既定 `~/.local/share/yamagoya-map/`）。人が書く記録は YAML、機械が書く記録は JSON・JSON Lines、取得した原文は HTML（[research.md](research.md) の7.、[data-model.md](data-model.md)）。

**Testing**: pytest。外部への接続は差し替えられる窓口にまとめ、テストでは手で作った固定の入力と応答を使う（constitution IV）。

**Target Platform**: 開発者の手元（macOS）。

**Project Type**: CLI（モノレポの `data/` に置く、scope `data` の Python プロジェクト）

**Performance Goals**: 特になし。数百件の施設を、API の上限の範囲で処理できればよい。

**Constraints**:

- 外部サービスの規約・robots.txt を守る（constitution III）。同じホストへの取得は数秒おきにする。
- LLM の抽出は API の上限に当たったら止まり、続きから再開できる。検索は同じ検索語で実行し直せる。
- 実データと API キーをリポジトリに入れない（AGENTS.md）。

**Scale/Scope**: 施設は数百件、公式ページは数百ページ、検索は2,000回以内。

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| 原則 | 判定 | 確かめた内容 |
|---|---|---|
| I. 必要になるまで作らない | 適合 | 作るのは spec の受け入れ条件に必要な CLI と記録だけ。データベース、クラウドでの実行、Web アプリは作らない。LLM の提供元は比べるために3つ実装するが、選んだあとは、使わない提供元の実装と比較のためのサブコマンドを残さない。 |
| II. 取得したデータの意味を変えない | 適合 | 値は原文の表記のまま持ち、比較用のキーは競合の判定にだけ使う。値ごとに出典 URL と取得日時を付ける。欠損は空の配列、「なし」は原文の値として区別する（[contracts/dataset.md](contracts/dataset.md)）。LLM の値は引用が本文にないものを捨てる。データの契約は [data-model.md](data-model.md) と contracts/ で決めた。 |
| III. 取得先の規約を守る | 適合 | サービス単位の確認は [research.md](research.md) の10.、公式ページと比較対象の資料の確認は人が書く記録（[data-model.md](data-model.md)）に残す。取得・原文の保存・LLM への送信の3つの用途がすべて `可`（data-model.md の「取得可」）のページだけを取得する。 |
| IV. 再現できる形で検証する | 適合 | 外部への接続を差し替えられる窓口にまとめ、テストは固定の入力だけで通す。 |

Phase 1 の設計のあとに見直し、違反はなかった。

## Project Structure

### Documentation (this feature)

```text
specs/001-mountain-hut-dataset/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   ├── cli.md
│   ├── dataset.md
│   └── evaluation.md
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
mise.toml                 # Python と uv のバージョン
.github/dependabot.yml    # uv のエコシステムを追加
data/
├── pyproject.toml
├── uv.lock
├── schema/               # 生成した JSON Schema（コミットする）
├── src/yamagoya_data/
│   ├── cli.py            # サブコマンド
│   ├── workdir.py        # 作業データの保存先の読み書き
│   ├── records.py        # 記録の読み込みと、記録をまたぐ検証
│   ├── models/           # 型（pydantic）: common、records、machine、dataset、evaluation
│   ├── sources/          # 外部への窓口: overpass、tavily、municipalities、fetch、scope、llm/
│   └── pipeline/         # normalize、extract、values、coordinates、address、period、conflicts、build、evaluate、compare
└── tests/
    ├── fixtures/         # 手で作った固定のページ・応答・記録
    ├── unit/
    └── integration/      # 受け入れシナリオごとの CLI の通し
```

**Structure Decision**: モノレポの `data/` に、scope `data` の Python プロジェクトを1つ置く。後で作る TypeScript の Web アプリ（scope `app`）とはディレクトリを分ける。`pyproject.toml` を初めて追加する PR で、`.github/dependabot.yml` に uv のエコシステムを追加し、AGENTS.md にディレクトリ構成とコマンドを書く（AGENTS.md）。

## Complexity Tracking

違反はないので、記入しない。
