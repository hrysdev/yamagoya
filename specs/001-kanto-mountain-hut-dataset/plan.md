# Implementation Plan: 関東の山小屋データセット

**Branch**: `spec/001-kanto-mountain-hut-dataset-plan` | **Date**: 2026-12-09 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-kanto-mountain-hut-dataset/spec.md`

## Summary

関東の営業小屋と避難小屋のうち、規約で使える公式サイトを持つ施設を、営業の判断に要る項目とともに JSON のデータセットにする。Python の CLI で、環境省の一覧表と都県・市町村の一覧から候補を取り込み（どちらも Cloudflare Workers AI の LLM で構造解析する）、公式サイトの URL が同じ候補をプログラムが1つの施設にまとめる。人は、公式サイトの URL を持たない候補に URL を付けるか、誤ったリンク先を書き換え、公式サイトごとに規約の確認・種別・廃業を記録する。1回のバッチで、施設ごとに公式サイトを robots.txt の範囲でたどって取得し、Workers AI の無料枠で引用と構造（書かれていれば緯度・経度の位置も）を取り出し、応答の形と引用で裏づけられない値を捨ててから出力する。収録しなかった施設は理由を付けて一覧にし、比較の一覧で収録率を測る（[research.md](research.md)）。

## Technical Context

**Language/Version**: Python 3.15（mise で固定）

**Primary Dependencies**: pydantic v2、Typer、httpx（`AsyncClient` と asyncio で並行して取得し、Workers AI の OpenAI 互換の窓口も呼ぶ）、selectolax、pypdf、PyYAML、platformdirs。dev 依存は Ruff、ty、pytest。

**Storage**: リポジトリの外の作業データの置き場所。人が書く記録は YAML、機械が書く記録はバッチごとの JSON Lines、取得した原文は HTML・PDF。

**Testing**: pytest。取得と Workers AI の呼び出しは httpx の `MockTransport` で、手で作った固定の入力を使う。

**Target Platform**: 開発者の手元（macOS）

**Project Type**: CLI（`data/` の Python プロジェクト、scope `data`）

**Performance Goals**: 公式サイトを、ホストが違う施設は並行して取得し、逐次に取得しない（同時に8ホストまで）。

**Constraints**: 取得先の規約と robots.txt を守り、同じホストへは5秒以上空ける。LLM は Workers AI の無料枠（1日 10,000 Neurons）の中で使い、1分あたりの回数を超えないよう要求の間を空け、1日の上限で止まったら同じバッチを続きから再開する（1日に20施設ほどなので、数日に分けて回す）。実データと API トークンをコミットしない。

**Scale/Scope**: 施設は100〜150件、公式サイトのページは1施設30ページまで（多くても4,500ページ）。

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| 原則 | 判定 | 確かめた内容 |
|---|---|---|
| I. 必要になるまで作らない | 適合 | 受け入れ条件に要る CLI と記録だけを作る。環境省の一覧表と都県・市町村の一覧は公式サイトと同じ構造解析と照合で読み、一覧ごとの読み取りの規則は持たない。候補は公式サイトの URL が同じものを施設にまとめ、名前で名寄せする規則は持たない。同じ一覧を取り込み直すときだけ、人が書き加えた公式サイトの URL と候補 ID を、同じ一覧の中で正規化した名前が同じ候補に引き継ぐ。データベース、Web アプリ、定期の実行は作らない。 |
| II. 取得したデータの意味を変えない | 違反（Complexity Tracking） | 構造解析の値は、予約のリンクのほかは引用とそのページを持ち、引用がページの本文にない値と、年月日と緯度・経度の数字が引用にない値を捨てる。公式サイトの項目と予約のリンクのほかの値に値を取ったページの URL を付け、その出典と日時を施設ごとの出典の一覧で分かるようにする。公式サイトの項目と予約のリンクは、それ自体が URL で開いて確かめられ、公式サイトの URL と予約のリンクを見つけたページが施設の出典の一覧に入るので、出典と時点の追跡は施設の出典の一覧からたどれることで満たす。取れなかった項目は空にする。年を補わない。値の文は本文の写しの引用だけで持ち、整形・編集しない。出典が「なし」と明示した内容は、値になることも空になることもあり、取れなかった場合と区別できるようにしない（FR-008）。施設の出典の一覧は同じ URL を最新の取得の日時の1件にするので、同じ URL が違う日時で入ると古い値に新しい日時が付く（FR-007）。 |
| III. 取得先の規約を守る | 適合 | サービスの規約は [research.md](research.md) に、出典のサイトごとと公式サイトごとの規約の確認は記録（[data-model.md](data-model.md)）に残す。規約の `使える` は、自動での収集・AI での利用・転載のどれも、法で認められた場合の例外なしには禁じていないこととし、法の解釈の根拠を [research.md](research.md) の8. に書く。規約で使えない出典は取得せず、robots.txt はどの出典でもプログラムが取得のときに確かめ、取得の記録に結果を残す。公式サイトと一覧の本文は、電話番号・メールアドレスを伏せてから、送った内容を学習に使わず推論の入出力を原則として残さない Workers AI に送る（[research.md](research.md) の8.）。 |
| IV. 再現できる形で検証する | 適合 | HTTP と LLM を差し替えられる窓口にまとめ、テストは固定の入力だけで通す。 |

Phase 1 の設計のあとに見直した。II の2つの違反は、Complexity Tracking に理由を書いた。

## Project Structure

### Documentation (this feature)

```text
specs/001-kanto-mountain-hut-dataset/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── cli.md
│   └── dataset.md
└── tasks.md             # /speckit-tasks で作る
```

### Source Code (repository root)

```text
mise.toml
.github/dependabot.yml        # uv のエコシステムを追加
data/
├── pyproject.toml
├── uv.lock
├── schema/                   # 生成した JSON Schema（コミットする）
├── src/yamagoya_data/
│   ├── __init__.py
│   ├── cli.py                # Typer のサブコマンド
│   ├── config.py             # 環境変数と作業データの置き場所
│   ├── models.py             # 記録と出力の型
│   ├── storage.py            # 記録と原文の読み書き
│   ├── lists.py              # 一覧（環境省の一覧表と都県・市町村の一覧）の取り込み
│   ├── fetcher.py            # 取得、robots.txt、転送、リンクのたどり、ホストごとの並行
│   ├── llm.py                # Workers AI の窓口、応答の検証、要求の間隔
│   ├── extraction.py         # 構造解析と引用の照合
│   ├── inclusion.py          # 収録の判定と除外の集計
│   ├── build.py              # バッチ（取得・取り出し・出力）と再開
│   └── evaluation.py
└── tests/
    ├── fixtures/
    ├── unit/
    └── integration/
```

**Structure Decision**: `data/` に、自分の `uv.lock` を持つ Python プロジェクトを1つ置き、後で作る Web アプリ（scope `app`）と分ける。名前は AGENTS.md の scope `data` に揃える。Python のプロジェクトが増えたら uv workspace を、JS のパッケージが増えたら pnpm workspace を検討する。`pyproject.toml` を追加する PR で、`.github/dependabot.yml` と AGENTS.md も更新する。

## Complexity Tracking

| 違反 | 必要な理由 | 原則に従う代わりを退けた理由 |
|---|---|---|
| II の「値が取れなかった場合と、出典が「なし」と明示している場合を区別できるようにする」に反し、「なし」と明示した内容を、取れなかった場合と区別できるようにしない（FR-008） | 利用者は必ず公式サイトに目を通すので、データセットの情報は簡潔でよいと利用者が決めた（spec の Clarifications） | `なし（明示）` の状態を持つ: 状態と、それに伴う照合の規則が増えるのに、登山者が得るものが少ない |
| II の「どの値も、出典と取得した時点を追跡できるようにする」から外れ、施設の出典の一覧で同じ URL を最新の取得の日時の1件にするので、同じ URL が違う日時で入ると、古い値に新しい日時が付く（FR-007） | 起きるのは、人が施設の記録に書いた種別・廃業の出典が、一覧や公式サイトのページと同じ URL で、取得した日時が違う場合などに限られる。種別を一覧から取らなくなり、人が一覧を読んで写す場面がなくなったので、まれな場合だけが残る（spec の Clarifications Session 2026-12-12）。同じ一覧の候補は取り込み直しで置き換わるので、一覧の候補どうしでは起きない。日時は、その URL を最後に取得した日時として意味を保つ | 同じ URL を取得した日時ごとに出典の一覧に持つ: 値ごとにどの日時の出典かを持つことになり、値ごとに出典を持たない決定（spec の Clarifications Session 2026-12-11）と出典の一覧の簡潔さを崩す |
