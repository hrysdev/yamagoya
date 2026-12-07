# Implementation Plan: 関東の山小屋データセット

**Branch**: `spec/001-kanto-mountain-hut-dataset-plan` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-kanto-mountain-hut-dataset/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

関東の1都6県の営業小屋と避難小屋のうち、規約で使える公式サイトを持つ施設を、営業の判断に要る項目とともに JSON と CSV のデータセットにする。Python の CLI で、環境省の一覧表から候補を取り込み、人が公式サイト・規約・種別・位置を記録する。公式ページは規約と robots.txt を確かめてから取得し、Gemini API の無料枠の structured output で値と原文の引用を取り出し、引用が本文にない値を捨てる。収録しなかった施設は理由ごとに記録し、比較の一覧で収録率を測る。技術の選定の根拠は [research.md](research.md) にある。

## Technical Context

**Language/Version**: Python 3.15（mise で固定）

**Primary Dependencies**: pydantic v2、Typer、httpx、Protego、selectolax、pypdf、PyYAML、platformdirs、google-genai。dev 依存は Ruff、ty、pytest、RESPX。ビルドバックエンドは `uv_build`（[research.md](research.md) の5.）。外部サービスは Gemini API の無料枠（[research.md](research.md) の4.）。

**Storage**: リポジトリの外の作業データの置き場所（既定は platformdirs の利用者のデータの置き場所）。人が書く記録は YAML、機械が書く記録は JSON Lines、取得した原文は HTML・PDF（[data-model.md](data-model.md)）。

**Testing**: pytest。外部への接続（HTTP、LLM）は差し替えられる窓口にまとめ、テストでは手で作った固定の入力と応答を使う。HTTP は RESPX で差し替える。

**Target Platform**: 開発者の手元（macOS）。

**Project Type**: CLI（モノレポの `data/` に置く、scope `data` の Python プロジェクト）

**Performance Goals**: 特になし。100〜150施設、数百ページを、API の上限の範囲で処理できればよい。

**Constraints**:

- 取得先の規約と robots.txt を守る。同じホストへの取得は数秒おきにする。
- LLM の抽出は無料枠の中で行い、1分・1日の上限に当たったら止まり、続きから再開できる。
- 実データと API キーをリポジトリに入れない（AGENTS.md）。

**Scale/Scope**: 施設は100〜150件、公式ページは数百ページ。

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| 原則 | 判定 | 確かめた内容 |
|---|---|---|
| I. 必要になるまで作らない | 適合 | 作るのは spec の受け入れ条件に要る CLI と記録だけ。都県・市町村の一覧の取り込みや公式サイトの自動の探索は作らず、人が記録する。データベース、Web アプリ、定期の実行は作らない。 |
| II. 取得したデータの意味を変えない | 適合 | 値は原文の表記と引用を持ち、引用・原文の表記・構造にした営業期間・リンク先が本文で裏づけられない値や構造を捨てる。名前・都県・公式サイトも出典付きで持つ。すべての値に出典と取得日時を付け、`取れなかった` と `なし（明示）` を分ける（[contracts/dataset.md](contracts/dataset.md)）。営業期間の構造化では、日の決まらない表記を「決まらない」として残す。 |
| III. 取得先の規約を守る | 適合 | サービス単位の確認は [research.md](research.md) の10.、施設の公式サイトの確認は施設の記録（[data-model.md](data-model.md)）に残す。取得か原文の保存が `可` でない URL は取得せず、LLM への送信が `可` でない URL と、個人情報が載っていないと確かめていない本文は LLM に送らない。都県・市町村の一覧と地理院地図の規約の確認も、出典の規約の確認として記録し、候補と位置から参照する。 |
| IV. 再現できる形で検証する | 適合 | HTTP と LLM を差し替えられる窓口にまとめ、テストは固定の入力だけで通す。 |

Phase 1 の設計のあとに見直し、違反はなかった。

## Project Structure

### Documentation (this feature)

```text
specs/001-kanto-mountain-hut-dataset/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
│   ├── cli.md
│   └── dataset.md
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
mise.toml                     # Python と uv のバージョン
.github/dependabot.yml        # uv のエコシステムを追加
data/
├── pyproject.toml            # 依存、[project.scripts]、Ruff・ty・pytest の設定
├── uv.lock
├── schema/                   # 生成した JSON Schema（コミットする）
├── src/yamagoya_data/
│   ├── __init__.py
│   ├── __main__.py           # python -m yamagoya_data
│   ├── cli.py                # Typer のアプリとサブコマンド
│   ├── config.py             # 環境変数と作業データの置き場所
│   ├── models.py             # 記録と出力の型（pydantic）
│   ├── storage.py            # 記録（YAML・JSON Lines）と原文の読み書き
│   ├── env_list.py           # 環境省の一覧表の PDF の読み取り
│   ├── fetcher.py            # HTTP の取得、robots.txt、転送の確認
│   ├── llm.py                # Gemini API への窓口
│   ├── extraction.py         # 抽出と引用の照合
│   ├── periods.py            # 営業期間の照合と、指定した日の判定
│   ├── inclusion.py          # 関東・収録の判定と除外の集計
│   ├── build.py              # 出力（JSON・CSV・excluded.json）
│   └── evaluation.py         # 比較の一覧との照合（SC-001）
└── tests/
    ├── conftest.py
    ├── fixtures/             # 手で作った固定のページ・応答・記録
    ├── unit/
    └── integration/          # 受け入れシナリオごとの CLI の通し
```

**Structure Decision**: モノレポの `data/` に、scope `data` の Python プロジェクトを1つ置く。後で作る TypeScript の Web アプリ（scope `app`）とはディレクトリを分ける。`pyproject.toml` を初めて追加する PR で、`.github/dependabot.yml` に uv のエコシステムを追加し、AGENTS.md にディレクトリ構成とコマンドを書く（AGENTS.md）。

## Complexity Tracking

違反はないので、記入しない。
