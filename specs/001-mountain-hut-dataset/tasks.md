---

description: "Task list for 関東の山小屋データセット"
---

# Tasks: 関東の山小屋データセット

**Input**: Design documents from `specs/001-mountain-hut-dataset/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: spec の各ユーザーストーリーの Independent Test と constitution IV が、外部に接続しない自動テストを求めているので、テストの作業を含める。テストは `data/tests/fixtures/` の手で作った固定の入力だけを使う。

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Python プロジェクトは `data/`（plan.md の Project Structure）。パッケージは `data/src/yamagoya_data/`、テストは `data/tests/`。
- 「data-model.md 〇〇.△△」は、data-model.md の記録「〇〇」の項目「△△」を指す。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Python 3.13 と uv のバージョンを固定する `mise.toml` をリポジトリのルートに作る
- [ ] T002 `data/pyproject.toml` を作り、research.md の5.の依存（pydantic、jsonschema、httpx、trafilatura、PyYAML、openpyxl）と dev 依存（ruff、mypy、pytest）を入れ、`yamagoya-data` のエントリポイントを `yamagoya_data.cli:main` にして、`uv lock` で `data/uv.lock` を作る
- [ ] T003 ruff・mypy・pytest の設定を `data/pyproject.toml` に書く
- [ ] T004 [P] `.github/dependabot.yml` を作り、`data/` の uv のエコシステムを追加する（AGENTS.md）
- [ ] T005 [P] AGENTS.md に `data/` のディレクトリ構成と、quickstart.md の1.のコマンドを書く

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 複数のユーザーストーリーに共通するデータの契約と、外部への窓口の土台

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Tests for Foundational

- [ ] T006 [P] 比較用のキー（data-model.md 共通の型.比較用のキー）の単体テストを `data/tests/unit/test_normalize.py` に書く（全角・半角、空白、桁区切り）
- [ ] T007 [P] 取得範囲（data-model.md 共通の型.取得範囲）の判定の単体テストを `data/tests/unit/test_scope.py` に書く（オリジンの違い、`/huts/` と `/huts-old/`）
- [ ] T008 [P] 人の記録の読み込みで、必須の項目が欠けた記録を一覧で示して止まることの単体テストを `data/tests/unit/test_records.py` に書く（FR-022）
- [ ] T009 [P] 生成した JSON Schema が `data/schema/` と一致することを確かめるテストを `data/tests/unit/test_schema.py` に書く（FR-020）

### Implementation for Foundational

- [ ] T010 [P] 共通の型（data-model.md 共通の型.日時・施設 ID・候補 ID・取得 ID・値 ID・原文の値）を `data/src/yamagoya_data/models/common.py` に作る
- [ ] T011 [P] 比較用のキー（data-model.md 共通の型.比較用のキー）を `data/src/yamagoya_data/pipeline/normalize.py` に作る
- [ ] T012 [P] 取得範囲の判定（data-model.md 共通の型.取得範囲）を `data/src/yamagoya_data/sources/scope.py` に作る
- [ ] T013 作業データの保存先（`YAMAGOYA_WORKDIR`、既定 `~/.local/share/yamagoya-map/`）と、YAML・JSON・JSON Lines の読み書きを `data/src/yamagoya_data/workdir.py` に作る（research.md の7.）
- [ ] T014 人が書く記録の型を `data/src/yamagoya_data/models/records.py` に作る。必須の項目と値の範囲は次の data-model.md の項目に従う: 人が追加する候補.候補 ID・見つけた場所の URL・見つかったときの名前・根拠・日時、候補の採否.採否・根拠・日時・施設 ID、同一性の判定.候補 ID の組・判定・根拠・日時、公式ページの対応.URL・公式性の根拠・施設・規約の確認・公式サイトとして出す、座標の記録.OSM の候補の選択・地理院地図の座標、競合の選択.施設 ID・項目・組の値・選んだ値・根拠・日時、種別の分類と付与.分類・付与、比較対象.版・取得日・対象範囲・出典・施設・重複の判定・対応、LLM の選定の正解.取得 ID・施設 ID・項目・値
- [ ] T015 機械が書く記録の型を `data/src/yamagoya_data/models/machine.py` に作る。項目は次の data-model.md の項目に従う: OSM の取り込み（完了した日時と問い合わせ）、候補.候補 ID・見つけた方法・OSM の分類で見つかったか・見つけた場所の URL・見つかったときの名前・見つかったときの座標・取得日時・検索語・検索の日時、取得の記録.取得 ID・URL・日時・結果・理由・原文、抽出の記録.値 ID・施設 ID・項目・値・引用・適用年・適用期間・料金のプラン・単位・設備名、市区町村の一覧（市区町村名と都道府県名の組、取得日時、出典 URL）
- [ ] T016 記録をまたぐ検証（data-model.md 候補の採否.採否 の `採用` の条件、同一性の判定.判定 の `別の施設` との矛盾）と、サブコマンドが使う記録だけを確かめる読み込み、機械が記録した候補と data-model.md 人が追加する候補 を合わせた候補の一覧を `data/src/yamagoya_data/records.py` に作る（FR-002〜FR-004、FR-022）
- [ ] T017 データセットの出力の型を contracts/dataset.md のとおりに `data/src/yamagoya_data/models/dataset.py` に作る
- [ ] T018 [P] 評価結果の出力の型を contracts/evaluation.md のとおりに `data/src/yamagoya_data/models/evaluation.py` に作る
- [ ] T019 サブコマンドの枠と、終了コード・記録の検証の共通処理を contracts/cli.md の「共通」のとおりに `data/src/yamagoya_data/cli.py` に作る
- [ ] T020 `schema` サブコマンドを `data/src/yamagoya_data/cli.py` に作り、`data/schema/dataset.schema.json` と `data/schema/evaluation.schema.json` を生成してコミットする（contracts/cli.md）

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - 関東の山小屋の一覧を受け取る (Priority: P1) 🎯 MVP

**Goal**: 候補を集め、人が採否と公式ページを記録し、公式ページから表示名と住所を取り出して、採用した施設を識別子・表示名・座標・住所・種別付きの作業版と完成版として出力する。

**Independent Test**: 固定の候補データ・採否の記録・公式ページ・LLM の応答を入力にして `build work` を実行し、採用した施設だけが識別子・表示名・座標・出典付きで出力されることを確かめる（spec US1 の Independent Test）。

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T021 [P] [US1] 固定の入力を `data/tests/fixtures/us1/` に作る（OSM の応答、Tavily の応答、公式ページの HTML、LLM の応答、人の記録、市区町村の一覧）。実データは使わない
- [ ] T022 [P] [US1] Overpass の応答から候補を作る単体テストを `data/tests/unit/test_overpass.py` に書く（名前と座標以外のタグを保存しない、data-model.md 候補.OSM の分類で見つかったか、取り込みの完了の記録と再実行の停止）
- [ ] T023 [P] [US1] Tavily の応答から候補を作る単体テストを `data/tests/unit/test_tavily.py` に書く（同じ URL の候補を増やさない、本文の抜粋を保存しない）
- [ ] T024 [P] [US1] 取得の単体テストを `data/tests/unit/test_fetch.py` に書く（3つの用途のどれかが `可` でないページの見送り、取得範囲の中と外への転送、失敗の記録）
- [ ] T025 [P] [US1] 抽出の単体テストを `data/tests/unit/test_extract.py` に書く（引用が本文にない値と、引用に値が含まれない値を捨てる、施設ごとの値、値 ID の付け方）
- [ ] T026 [P] [US1] 住所と都県の単体テストを `data/tests/unit/test_address.py` に書く（都道府県名あり、都道府県名なしで市区町村名が1つに決まる・決まらない、市区町村まで分からない表記）
- [ ] T027 [P] [US1] 時期を持たない項目の競合の組の単体テストを `data/tests/unit/test_conflicts_timeless.py` に書く（同じページの値を比べない、つながりで1つの組にする、選択の記録の有効・無効）
- [ ] T028 [US1] spec US1 の受け入れシナリオ1〜17を、`build work` と `build complete` の通しで確かめる統合テストを `data/tests/integration/test_us1.py` に書く

### Implementation for User Story 1

- [ ] T029 [P] [US1] Overpass の窓口を `data/src/yamagoya_data/sources/overpass.py` に作る（research.md の2.、data-model.md OSM の取り込み・候補.OSM の分類で見つかったか・見つかったときの座標）
- [ ] T030 [P] [US1] Tavily の窓口を `data/src/yamagoya_data/sources/tavily.py` に作る（research.md の3.、data-model.md 候補.見つけた場所の URL・見つかったときの名前）
- [ ] T031 [P] [US1] 総務省の全国地方公共団体コードの取り込みを `data/src/yamagoya_data/sources/municipalities.py` に作る（research.md の11.、data-model.md 市区町村の一覧）
- [ ] T032 [US1] `osm`・`search`・`municipalities` サブコマンドを `data/src/yamagoya_data/cli.py` につなぐ（contracts/cli.md）
- [ ] T033 [US1] robots.txt の判定、3つの用途の確認（data-model.md 公式ページの対応.規約の確認）、転送の扱い、取得の記録、原文の保存を `data/src/yamagoya_data/sources/fetch.py` に作り、`fetch` サブコマンドをつなぐ（research.md の6.、FR-008、FR-014）
- [ ] T034 [US1] LLM の窓口の共通の形（本文と施設名を渡し、施設ごとに値と引用を受け取る）と、strict の JSON Schema を `data/src/yamagoya_data/sources/llm/base.py` に作る。スキーマは表示名・住所と FR-009 の項目のすべて（data-model.md 抽出の記録の各項目）を含める
- [ ] T035 [P] [US1] Groq の窓口を `data/src/yamagoya_data/sources/llm/groq.py` に作る。T034 の共通の形に合わせる（research.md の4.）
- [ ] T036 [P] [US1] Anthropic の窓口を `data/src/yamagoya_data/sources/llm/anthropic.py` に作る。T034 の共通の形に合わせる（research.md の4.）
- [ ] T037 [P] [US1] DeepInfra の窓口を `data/src/yamagoya_data/sources/llm/deepinfra.py` に作る。T034 の共通の形に合わせる（research.md の4.）
- [ ] T038 [US1] 抽出（引用の確認、値 ID、提供元ごとの記録、API の上限での停止と再開）と `extract` サブコマンドを `data/src/yamagoya_data/pipeline/extract.py` と `data/src/yamagoya_data/cli.py` に作る（contracts/cli.md、data-model.md 抽出の記録）
- [ ] T039 [US1] ページごとに使う値の決め方（data-model.md「施設の値の決め方」1.）を `data/src/yamagoya_data/pipeline/values.py` に作る
- [ ] T040 [US1] 座標の決め方（data-model.md「施設の値の決め方」2.、座標の記録）を `data/src/yamagoya_data/pipeline/coordinates.py` に作る
- [ ] T041 [US1] 住所の確認と都県の決め方（data-model.md「施設の値の決め方」3.・6.）を `data/src/yamagoya_data/pipeline/address.py` に作る
- [ ] T042 [US1] 時期を持たない項目の競合の組と、出す値の決め方（data-model.md「施設の値の決め方」4.・5.、競合の選択）を `data/src/yamagoya_data/pipeline/conflicts.py` に作る
- [ ] T043 [US1] 作業版と完成版の組み立て（表示名・座標・住所・都県・公式サイトのリンク、問題の一覧、完成版の中止）と `build` サブコマンドを `data/src/yamagoya_data/pipeline/build.py` と `data/src/yamagoya_data/cli.py` に作る（contracts/dataset.md、FR-018、FR-019）。種別は実行のたびに data-model.md 種別の分類と付与 を読んで決め、付与のない施設を `未分類` とする。US1-16 で完成版を生成できるようにするため、ここで入れる

**Checkpoint**: User Story 1 が単独で動き、テストで確かめられる

---

## Phase 4: User Story 2 - 収録率を測り、収集の改善に使う (Priority: P2)

**Goal**: 比較対象の版と作業版のファイルから、収録率・内訳・漏れている施設・検証できていない範囲を出す。

**Independent Test**: 固定の比較対象と固定の作業版を入力にして `evaluate` を実行し、収録率・内訳・漏れている施設の一覧が期待どおりに出ることを確かめる（spec US2 の Independent Test）。

### Tests for User Story 2

- [ ] T044 [P] [US2] 固定の比較対象と作業版を `data/tests/fixtures/us2/` に作る
- [ ] T045 [US2] spec US2 の受け入れシナリオ1〜5と、同じ入力から同じ出力になること（SC-005）、全体が0件のとき、`--osm-category-only` を確かめる統合テストを `data/tests/integration/test_us2.py` に書く

### Implementation for User Story 2

- [ ] T046 [US2] 評価（data-model.md 比較対象.重複の判定・対応、contracts/evaluation.md の数え方と並び順）を `data/src/yamagoya_data/pipeline/evaluate.py` に作る
- [ ] T047 [US2] `evaluate` サブコマンド（`--dataset`、`--osm-category-only`、`--output`）を `data/src/yamagoya_data/cli.py` に作る（contracts/cli.md）

**Checkpoint**: User Story 1 と 2 がそれぞれ単独で動く

---

## Phase 5: LLM の選定（実装の初めに一度だけ）

**Purpose**: research.md の4.のとおり、3つの提供元から1つを選ぶ。US3 の抽出の結果を比べる必要があるので、US3 の前に行う。

- [ ] T048 正解と抽出の記録を比べる `compare-extract` を `data/src/yamagoya_data/pipeline/compare.py` と `data/src/yamagoya_data/cli.py` に作り、単体テストを `data/tests/unit/test_compare.py` に書く（contracts/cli.md の「LLM の選定の間だけのサブコマンド」）
- [ ] T049 3つの提供元の規約を、実データを送る前に確かめて research.md の10.に追記する。規約が research.md の10.の条件を満たすと確かめられない提供元には実データを送らず、比較から外す。人が日本語の公式ページ20〜30件の正解を作業データの保存先に用意し、残った提供元で `extract` と `compare-extract` を実行して、1つを選ぶ。項目ごとの正解率に加えて、strict モードが守られるかと、引用が施設・項目・適用年を正しく指すかも比べる。選んだ理由を research.md の4.に追記する（quickstart.md の2.の1.と3.、research.md の4.）
- [ ] T050 選ばなかった提供元の窓口と `compare-extract`、`extract` と `build` の `--provider` を削除し、contracts/cli.md と quickstart.md を選定のあとの契約に合わせる。`--provider` を使っている US1 のテストも合わせて直し、通ることを確かめる（plan.md の Constitution Check の I.）

---

## Phase 6: User Story 3 - 各施設の、山行計画に必要な情報を受け取る (Priority: P3)

**Goal**: FR-009 の項目を、出典付きで、時期・プラン・単位・設備名を区別して出力する。

**Independent Test**: 期待値が分かっている固定の公式ページと固定の施設データを入力にして作業版を出力し、各項目が期待どおりに出ることを確かめる（spec US3 の Independent Test）。

### Tests for User Story 3

- [ ] T051 [P] [US3] 固定の公式ページと LLM の応答を `data/tests/fixtures/us3/` に作る（水場の掲載なしと「水場なし」、2つの営業期間、年のない営業期間、予約先のリンク、1ページに複数の施設、取得禁止のページ、料金の各シナリオ）
- [ ] T052 [P] [US3] 適用期間を月日の範囲として読み取る単体テストを `data/tests/unit/test_period.py` に書く（月だけの表記、適用年の扱い、読み取れない表記）
- [ ] T053 [P] [US3] 時期を持つ項目と、料金・設備の比べる単位の単体テストを `data/tests/unit/test_conflicts_timed.py` に書く（data-model.md「施設の値の決め方」4.・5.）
- [ ] T054 [US3] spec US3 の受け入れシナリオ1〜13を確かめる統合テストを `data/tests/integration/test_us3.py` に書く

### Implementation for User Story 3

- [ ] T055 [P] [US3] 適用期間の読み取り（data-model.md「施設の値の決め方」4.の時期）を `data/src/yamagoya_data/pipeline/period.py` に作る
- [ ] T056 [US3] 営業期間・料金の時期と、料金のプラン・単位、設備名の比べる単位を `data/src/yamagoya_data/pipeline/conflicts.py` に加える（data-model.md 抽出の記録.適用年・適用期間・料金のプラン・単位・設備名）
- [ ] T057 [US3] 宿泊の可否・標高・営業期間・料金・連絡先・設備・予約先のリンクの出力を `data/src/yamagoya_data/pipeline/build.py` に加える（contracts/dataset.md の施設・出典付きの値、FR-009〜FR-012）

**Checkpoint**: User Story 1〜3 がそれぞれ単独で動く

---

## Phase 7: User Story 4 - 種別を付けて完成版を出す (Priority: P4)

**Goal**: 独自の分類を変えても、施設データを集め直さずに出力に反映され、そろった施設だけで完成版が出ることを確かめる。種別の付与と `未分類` の扱いは US1 の T043 で入れている。

**Independent Test**: 固定の施設データと分類を入力にして、作業版と完成版の出力を確かめる（spec US4 の Independent Test）。

### Tests for User Story 4

- [ ] T058 [P] [US4] 固定の分類と付与を `data/tests/fixtures/us4/` に作る
- [ ] T059 [US4] spec US4 の受け入れシナリオ1〜6を確かめる統合テストを `data/tests/integration/test_us4.py` に書く。分類の追加・統合・名前の変更が、`fetch` と `extract` を実行し直さずに次の `build` に反映されることも確かめる（FR-017）

### Implementation for User Story 4

実装の作業はない。T043 の `build` が、実行のたびに分類と付与を読んで種別を決めるので、分類の変更は集め直さずに出力に反映される。

**Checkpoint**: すべてのユーザーストーリーが単独で動く

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T060 quickstart.md の1.のコマンドがすべて通ることを確かめる
- [ ] T061 quickstart.md の2.を実データで通し、SC-001〜SC-005 を確かめる。実データはコミットしない

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 依存なし
- **Foundational (Phase 2)**: Setup のあと。すべてのユーザーストーリーの前提
- **US1 (Phase 3)**: Foundational のあと
- **US2 (Phase 4)**: Foundational のあと。入力は作業版のファイルなので、US1 の実装がなくても固定の作業版でテストできる。実データで評価するには US1 が要る
- **LLM の選定 (Phase 5)**: US1 のあと（`extract` が要る）
- **US3 (Phase 6)**: US1 と LLM の選定のあと（US1 の取得・抽出・競合の組を広げる）
- **US4 (Phase 7)**: US1 のあと（US1 の `build` の種別の扱いを、分類の変更について確かめる）
- **Polish (Phase 8)**: すべてのあと

### Within Each User Story

- テストを先に書き、失敗することを確かめてから実装する
- 型 → 窓口 → 処理 → サブコマンドの順

### Parallel Opportunities

- Setup の T004・T005（T003 は T002 と同じ `data/pyproject.toml` を編集するので、T002 のあと）
- Foundational のテスト T006〜T009 と、T010〜T012、T018
- US1 のテスト T021〜T027、窓口 T029〜T031、LLM の窓口 T035〜T037（T034 のあと）
- US2 の T044〜T046 は、Foundational のあと US1 と並行して進められる。T047 は US1 と同じ `data/src/yamagoya_data/cli.py` を編集するので、US1 のサブコマンドをつないだあとに行う

---

## Parallel Example: User Story 1

```bash
# テストを並行して書く:
Task: "Overpass の応答から候補を作る単体テストを data/tests/unit/test_overpass.py に書く"
Task: "Tavily の応答から候補を作る単体テストを data/tests/unit/test_tavily.py に書く"
Task: "取得の単体テストを data/tests/unit/test_fetch.py に書く"

# 外部への窓口を並行して作る:
Task: "Overpass の窓口を data/src/yamagoya_data/sources/overpass.py に作る"
Task: "Tavily の窓口を data/src/yamagoya_data/sources/tavily.py に作る"
Task: "市区町村の一覧の取り込みを data/src/yamagoya_data/sources/municipalities.py に作る"
```

---

## Implementation Strategy

### 実装の PR の分け方

AGENTS.md のとおり、実装の PR はユーザー機能ごとに分け、400行を目安にする。

1. Setup と Foundational（データの契約と検証の基盤として1つの PR。超えるなら Setup を分ける）
2. US1 は大きいので、次の振る舞いごとに PR を分けて積む
   - 候補を集める（T021〜T023 の該当分、T029〜T032）
   - 公式ページを取得する（T024、T033）
   - 値を取り出す（T025、T034〜T038）
   - 作業版と完成版を出す（T026〜T028、T039〜T043）
3. US2（T044〜T047）
4. LLM の選定（T048〜T050）
5. US3（T051〜T057）
6. US4（T058〜T059）

### MVP First (User Story 1 Only)

1. Setup と Foundational を終える
2. US1 を終え、テストで確かめる
3. LLM の選定（T048〜T050）を済ませる。選ぶ前の実データの抽出は、比較に使う20〜30ページに限る
4. 実データで作業版を出し、一覧として使えるかを確かめる

### Incremental Delivery

US1 → US2 → LLM の選定 → US3 → US4 の順に、各段階で単独のテストが通る状態を保って積む。

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- 実データと API キーはコミットしない（AGENTS.md）
- 設計書にない振る舞いが要ると分かったら、実装を止めて spec の未決事項に書き、人に確認する（AGENTS.md）
