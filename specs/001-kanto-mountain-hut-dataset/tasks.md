---

description: "Task list for 関東の山小屋データセット"
---

# Tasks: 関東の山小屋データセット

**Input**: Design documents from `specs/001-kanto-mountain-hut-dataset/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: constitution IV と quickstart.md の1.が、受け入れシナリオを固定の入力で確かめるテストを求めるので、テストを含める。取得は httpx の `MockTransport`、Gemini は `llm.py` の窓口の差し替えで、外部に接続しない。テストはこのリポジトリのロジックだけを対象にし、ライブラリの振る舞いは確かめない（AGENTS.md）。

**Organization**: ユーザー機能ごとに分け、それぞれを独立に実装・確認できるようにする。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 別のファイルで、未完了のタスクに依存しないので、並行して進められる
- **[Story]**: タスクが属するユーザー機能（US1、US2、US3）

## Path Conventions

plan.md の Source Code のとおり、`data/` の Python プロジェクトに置く。ソースは `data/src/yamagoya_data/`、テストは `data/tests/`。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: ランタイムと `data/` のプロジェクトを用意する

- [ ] T001 Python 3.15 と uv を固定する `mise.toml` をリポジトリのルートに作る
- [ ] T002 `uv init` のアプリの構成で `data/` に `yamagoya-data` プロジェクトを作り、ビルドを uv_build、src レイアウト（`data/src/yamagoya_data/__init__.py`）にして、基盤で使う依存（pydantic、Typer、httpx、PyYAML、platformdirs）と dev 依存（Ruff、ty、pytest）を `data/pyproject.toml` に加え、`data/uv.lock` を作る。ほかの依存は、使うタスク（T019、T033、T034）で加える
- [ ] T003 Ruff（lint と format）、ty、pytest（`data/tests` を対象）の設定を `data/pyproject.toml` に書く
- [ ] T004 [P] uv のエコシステム（ディレクトリ `/data`）を `.github/dependabot.yml` に作る
- [ ] T005 [P] `.venv` とツールのキャッシュを無視する設定を `.gitignore` に書く
- [ ] T006 [P] `data/` の構成と、lint・format・型検査・テストのコマンド（quickstart.md の1.）を `AGENTS.md` に書く

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: すべてのユーザー機能が使う、設定・記録の型と読み書き・1つの URL の取得を作る

**⚠️ CRITICAL**: このフェーズが終わるまで、ユーザー機能の作業を始めない

- [ ] T007 [P] `YAMAGOYA_DATA_DIR` があればそれを、なければ platformdirs の置き場所を使うことを確かめるテストを `data/tests/unit/test_config.py` に書く
- [ ] T008 [P] YAML と JSON Lines の記録の読み書き、必須の項目が欠けた記録で止まること（公式サイトがあるのに規約の確認がない施設、規約が `使える` のに個人情報の確認がない施設を含む）、タイムゾーンのない日時を受け付けないことを確かめるテストを `data/tests/unit/test_storage.py` に書く
- [ ] T009 [P] `MockTransport` で、1つの URL の取得について、robots.txt が許さない URL を取得せずに `見送り（robots.txt）` にすること、robots.txt の応答が 4xx ならすべて許し、5xx か届かなければすべて許さないこと、転送を呼び出し側が許す範囲の中で robots.txt が許すときだけ追い、範囲の外への転送を `対象外`、robots.txt が許さない転送先を `見送り（robots.txt）` にすること、HTML・PDF の応答を `成功`、それ以外の種類を `対象外`、エラーを `失敗` にすること、最後に本文を返した URL、同じホストへの要求（robots.txt を含む）が5秒以上空くこと（差し替えた時計で）を確かめるテストを `data/tests/unit/test_fetcher.py` に書く
- [ ] T010 [P] `YAMAGOYA_DATA_DIR` と作業データの置き場所を `data/src/yamagoya_data/config.py` に作る（contracts/cli.md の環境変数）
- [ ] T011 [P] 共通の型を `data/src/yamagoya_data/models.py` に作る: 出典（data-model.md の 出典.URL、出典.種類、出典.取得した日時）、出典付きの値（data-model.md の 出典付きの値.値、出典付きの値.出典）、出典の規約の確認（data-model.md の 出典の規約の確認.サイト、出典の規約の確認.規約・ライセンス、出典の規約の確認.根拠、出典の規約の確認.使えるか、出典の規約の確認.確かめた日時）、候補（data-model.md の 候補.候補 ID、候補.名前・都県、候補.出典、候補.山域、候補.取り込んだ行）、施設（data-model.md の 施設.施設 ID、施設.候補 ID、施設.名前、施設.種別、施設.都県、施設.公式サイト、施設.規約の確認、施設.個人情報の確認、施設.位置、施設.休業・廃業）、取得の記録（data-model.md の 取得の記録.取得 ID、取得の記録.施設 ID、取得の記録.URL、取得の記録.日時、取得の記録.結果、取得の記録.最後に本文を返した URL、取得の記録.原文の置き場所）
- [ ] T012 記録（人が書く YAML、機械が書く JSON Lines）と原文の読み書き（contracts/cli.md の記録のパス、data-model.md の冒頭の記録の形）、必須の項目が欠けた記録での停止を `data/src/yamagoya_data/storage.py` に作る（data-model.md の冒頭）
- [ ] T013 Typer のアプリと、終了コード（0・1・2）と標準エラーへの理由の出力を `data/src/yamagoya_data/cli.py` に作り、コマンド `yamagoya-data` の入口を `yamagoya_data.cli:app` として `data/pyproject.toml` に登録する（contracts/cli.md）
- [ ] T014 1つの URL の取得を `data/src/yamagoya_data/fetcher.py` に作る: 差し替えられる httpx のクライアント、urllib.robotparser による robots.txt の判定（応答が 4xx ならすべて許し、5xx か届かなければすべて許さない）、手動の転送（呼び出し側が許す範囲の中で robots.txt が許すときだけ追う）、同じホストへの5秒の間隔、取得の結果と最後に本文を返した URL（data-model.md の 取得の記録.結果、取得の記録.最後に本文を返した URL）

**Checkpoint**: 記録を読み書きでき、1つの URL を robots.txt の範囲で取得できる

---

## Phase 3: User Story 1 - 関東の山小屋の一覧を見る (Priority: P1) 🎯 MVP

**Goal**: 規約で使える公式サイトを持つ関東の施設を、名前・種別・都県・山域・位置・休業の状態とともに1施設1件で出力し、収録しなかった施設を理由ごとに数え、比較の一覧で収録率を出す

**Independent Test**: 固定の記録と `MockTransport` で `build` し、施設ごとに名前・都県があり、位置は値か空の配列であること、関東の外の施設とテント場だけの候補が `dataset.json`・`excluded.json`・`found` のどれにも入らないこと、公式サイトのない施設、規約で使えない施設、robots.txt が公式サイトの URL を許さない施設、廃業の施設が入らず `excluded.json` に理由付きで載ることを確かめる（spec.md の US1 の受け入れシナリオ 1〜7）

### Tests for User Story 1

- [ ] T015 [P] [US1] `MockTransport` で、関東と関東の外の行を含む固定の PDF を取得し、関東の行だけを候補にし、山域を書かれたまま持ち、同じ行を二重に取り込まないこと、候補の出典が `--url` と取得した日時になること、URL のサイトの出典の規約の確認がないか `使えない` とき、robots.txt が URL を許さないときに止まることを確かめるテストを `data/tests/unit/test_moe_list.py` に書く（固定の PDF は `data/tests/fixtures/` に置く）
- [ ] T016 [P] [US1] 見つけた施設の数え方（施設の記録を1件と数え、複数の候補をまとめた施設も1件、休業・廃業の施設を含め、関東の外の施設は数えない。テント場だけの施設など種別が営業小屋・避難小屋でないものは施設の記録にならないので数えない）、使えない出典を除くこと（候補の値を加えてから除き、代表の名前を繰り上げ、種類が `施設の公式サイト` の出典は公式サイトの範囲にあり規約が `使える` ときだけ使い、除いたあとの都県で関東を判定し、出典がすべて除かれた値を捨て、名前・種別・都県か記録の `廃業` が残らない施設と、出典の規約の確認がない出典で止まる）、関東の判定（都県のどれかが関東の1都6県）、収録しない理由の順（公式サイトがない → 規約が `使えない` か公式サイトの URL が `見送り（robots.txt）` → 廃業）、理由ごとの件数と割合（件数0の理由も出し、施設が1件もなければ `ratio` が `null`）を、空の入力・関東の外の施設・施設にまとめていないテント場だけの候補・複数の候補をまとめた施設・休業と廃業の施設を含む固定の入力と期待する件数で確かめるテストを `data/tests/unit/test_inclusion.py` に書く
- [ ] T017 [P] [US1] 分母・収録数・漏れた施設の数え方（分母が `対象` の比較 ID の数で、`対象外` を数えないこと、施設 ID のない `対象` の比較 ID が漏れた施設に入ること、施設 ID があってもデータセットに載っていなければ漏れた施設に入ること、分母が0なら `coverage` が `null`）と、比較の一覧の行の出典に確認がなければ止まることを確かめるテストを `data/tests/unit/test_evaluation.py` に書く
- [ ] T018 [P] [US1] 固定の記録と `MockTransport` で `import-moe-list`・`build`・`evaluate` を実行し、US1 の受け入れシナリオ 1〜7（5. は管理する自治体の施設だけのページを公式サイトとし、規約が `使える` 場合）、位置が複数あり1つだけが指定した範囲に入る施設を、出力の位置だけで1件として挙げられること（SC-005）、robots.txt が公式サイトの URL を許さない施設が「公式サイトが規約で使えない」で `excluded.json` に載ること、記録の `休業` が出典付きで `status` に出ること、`batch_started_at` がバッチを始めた日時であること、出力の `dataset.json`・`excluded.json`・`evaluation.json` が出力の型（`models.py`）で読み直せることと、`dataset.json` が T020 の US1 の項目だけを持ち、FR-005 の項目を持たないことを確かめるテストを `data/tests/integration/test_us1_list.py` に書く

### Implementation for User Story 1

- [ ] T019 [P] [US1] 環境省の一覧表の PDF を fetcher で取得し、pypdf で読んで関東の行を候補にする処理を `data/src/yamagoya_data/moe_list.py` に作り、pypdf を `data/pyproject.toml` に加える（contracts/cli.md の `import-moe-list`、data-model.md の 候補.候補 ID、候補.名前・都県、候補.山域、候補.取り込んだ行、候補.出典）
- [ ] T020 [P] [US1] 比較の一覧の行（data-model.md の 比較の一覧.名前、比較の一覧.都県、比較の一覧.出典、比較の一覧.比較 ID）と比較 ID ごとの判断（data-model.md の 比較の一覧.対象か、比較の一覧.施設 ID）と、出力の `dataset.json`・`excluded.json`・`evaluation.json` の型を `data/src/yamagoya_data/models.py` に加える（contracts/dataset.md）。`dataset.json` の型は US1 の項目（`schema_version`、`batch_started_at`、施設の `id`、`names`、`type`、`prefectures`、`mountain_areas`、`positions`、`status`）だけにし、FR-005 の項目は US2 で加えるまで型にも JSON Schema にも含めない（空の配列は `取れなかった` を意味するので、空の配列で代わりにしない）。`excluded.json` と `evaluation.json` は contracts/dataset.md の形のとおりにする
- [ ] T021 [US1] `import-moe-list --url <URL>` を `data/src/yamagoya_data/cli.py` に加える（contracts/cli.md）
- [ ] T022 [US1] 使えない出典の除去、関東の判定、収録しない理由、見つけた施設の数と理由ごとの件数・割合を `data/src/yamagoya_data/inclusion.py` に作る（data-model.md の「収録するか」、施設.公式サイト、施設.規約の確認、施設.休業・廃業、出典の規約の確認、spec.md の FR-001c）
- [ ] T023 [US1] バッチの始まりと、規約が `使える` 関東の施設の公式サイトの URL の robots.txt の確認（許さなければ `見送り（robots.txt）` の取得の記録を残す）、施設に候補の名前・都県・山域を候補の出典付きで加えること（data-model.md の 施設.候補 ID）、記録の `休業` を出典付きの値のまま `status` に出すこと（data-model.md の「休業の状態」の1つ目）、収録する施設を `dataset.json` に、収録しなかった施設を `excluded.json` に書き出す処理を `data/src/yamagoya_data/build.py` に作る（data-model.md の「バッチ」、「収録するか」、施設.位置）
- [ ] T024 [US1] `build [--output-dir <DIR>]` を `data/src/yamagoya_data/cli.py` に加え、`import-moe-list`・`build` を `AGENTS.md` に加える（contracts/cli.md）
- [ ] T025 [US1] 分母・収録数・収録率・漏れた施設の計算を `data/src/yamagoya_data/evaluation.py` に作り、`evaluate [--dataset-dir <DIR>] [--output <PATH>]` を `data/src/yamagoya_data/cli.py` に加えて `AGENTS.md` にも加える（分母は `対象` の比較 ID の数。比較の一覧の行の出典に確認がなければ止まる。contracts/dataset.md の `evaluation.json`、data-model.md の 比較の一覧.対象か）
- [ ] T026 [US1] `schema [--output-dir <DIR>]` を `data/src/yamagoya_data/cli.py` に加え、生成した JSON Schema を `data/schema/` にコミットし、`schema` と JSON Schema の差分の確かめ方（quickstart.md の1.）を `AGENTS.md` に加える（contracts/cli.md）

**Checkpoint**: US1 だけで、関東の山小屋の一覧と収録しなかった施設の記録、収録率が出る

---

## Phase 4: User Story 2 - 泊まる候補の小屋の営業と予約の情報を見る (Priority: P2)

**Goal**: 1回のバッチで、施設ごとに公式サイトをたどって取得し、全ページをまとめて Gemini で構造解析して、引用で裏づけた FR-005 の項目の値と休業の情報をデータセットに加え、営業期間に指定した日の営業を条件の組み合わせで判定できる構造を持たせる

**Independent Test**: 固定の HTTP の応答と差し替えた LLM の応答で `build` し、各項目の値が、引用がそのページの本文にあり期待する値のとおりであること、`取れなかった` 項目が空の配列になること、営業期間の構造が出力に出ること、公式サイトに書かれた休業が状態になることを確かめる（spec.md の US2 の受け入れシナリオ 1〜5）

### Tests for User Story 2

- [ ] T027 [P] [US2] 電話番号とメールアドレスを伏せることを確かめるテストを `data/tests/unit/test_masking.py` に書く
- [ ] T028 [P] [US2] 引用の照合（NFKC 正規化と空白の除去、引用が値のページの本文にない値と、値のページがそのバッチの `成功` した取得でない値を捨てること、適用される年と営業期間の構造の年・月・日のどれかが引用の数字にない値を捨てること、引用の「2026」の中の「6」を月の6と見なさないこと、`<a href="/reserve">Web予約</a>` の相対リンクをページの URL で解決すること、同じ文字列で異なる URL を指す `a` 要素が2つある値を捨てること、PDF では引用に書かれた URL を使い、なければ捨てること）を確かめるテストを `data/tests/unit/test_quote_verification.py` に書く
- [ ] T029 [P] [US2] `MockTransport` で、公式サイトの URL から幅優先でリンクをたどり、同じホストで公式サイトの URL で始まる URL だけを取得すること、フラグメントを除いて同じ URL を二度取得しないこと、転送の結果すでに取得した URL に着いた取得を `対象外` にすること、`成功` が30件で取得を終えることを確かめるテストを `data/tests/unit/test_crawl.py` に書く
- [ ] T030 [P] [US2] 固定の HTTP の応答と差し替えた LLM で `build` し、施設ごとに取得してから LLM に1回だけ送ること、個人の氏名が載っている施設を送らずに `見送り` の記録を残すこと、公式サイトの URL の取得が `失敗` か `対象外` なら止まること、API の上限で止まったあと `build --resume` で同じバッチを続け、構造解析の記録がある施設を飛ばし、止まった施設を取得からやり直すこと、再開するバッチがなければ止まること、新しいバッチが前のバッチの記録を使わないこと（FR-013）を確かめるテストを `data/tests/integration/test_us2_batch.py` に書く
- [ ] T031 [P] [US2] 固定の HTTP の応答と差し替えた LLM の応答で `build` し、US2 の受け入れシナリオ 1〜5（営業期間・宿泊・予約の要否・公式サイト・予約のリンクが出典付きで出ること、`取れなかった` 項目が空になること、休業）、値の出典が値のページとその取得の日時になること、公式サイトの項目の出典がそのバッチの公式サイトの URL の取得になること、公式サイトの別のページの値もどれかを選ばずに残ること（FR-009）、営業期間の構造（期間と年、休業日、条件）が出力に出ること（SC-006、FR-014）、休業の情報が年を持たないか年がバッチを始めた日時の年と同じなら `status` が休業でそのページを出典に持ち、年が違えば休業にしないこと、記録の `休業` と公式サイトの休業の両方があれば両方の出典を持つこと、出力が出力の型（`models.py`）で読み直せることを確かめるテストを `data/tests/integration/test_us2_build.py` に書く

### Implementation for User Story 2

- [ ] T032 [P] [US2] 構造解析の記録（data-model.md の 構造解析の記録.施設 ID、構造解析の記録.解析したか、構造解析の記録.値、構造解析の記録.引用、構造解析の記録.ページ、構造解析の記録.適用される年、構造解析の記録.予約のリンクの URL、構造解析の記録.要るか・泊まれるか、構造解析の記録.営業期間の構造、構造解析の記録の項目の休業の情報）の型と、出力の `dataset.json` の施設に加える FR-005 の項目（`business_period`、`lodging`、`reservation_required`、`official_site`、`booking_links`。`condition` と `closed_days` の形は contracts/dataset.md）の型を `data/src/yamagoya_data/models.py` に加える
- [ ] T033 [P] [US2] google-genai の構造化出力で、1施設のページの本文をまとめて送り、項目ごとの値・引用・ページの URL を受け取る窓口を、テストで差し替えられる形で `data/src/yamagoya_data/llm.py` に作り、API の上限を止まる理由として返す。google-genai を `data/pyproject.toml` に加える（research.md の4.）
- [ ] T034 [US2] 公式サイトの範囲のリンクのたどり（幅優先、フラグメントの除去、すでに取得した URL の除外、`成功` 30件まで）を、HTML の `a` 要素を selectolax で読んで `data/src/yamagoya_data/fetcher.py` に加え、selectolax を `data/pyproject.toml` に加える（data-model.md の「取得の記録」）
- [ ] T035 [US2] 構造解析を `data/src/yamagoya_data/extraction.py` に作る: HTML の本文を selectolax で、PDF の本文を pypdf で取り出し、電話番号とメールアドレスを伏せ（research.md の5.）、個人の氏名が載っていない施設だけ全ページをページの URL 付きで LLM に1回送り、載っている施設は `見送り` の記録を残す（data-model.md の 施設.個人情報の確認、「構造解析の記録」）
- [ ] T036 [US2] 引用の照合（引用が値のページの本文にあること、値の数字が引用の数字にあること）と、予約のリンクの URL を引用を含む `a` 要素の `href` か PDF の引用から決める処理を `data/src/yamagoya_data/extraction.py` に加える（data-model.md の「引用の照合」）
- [ ] T037 [US2] バッチで、施設ごとに公式サイトの範囲を取得してから構造解析し、取得の記録と構造解析の記録をバッチごとに書き、公式サイトの URL の取得が `失敗` か `対象外` なら止まり、`--resume` で最後のバッチを続ける処理と、構造解析の値から FR-005 の項目と休業の状態を作って `dataset.json` に書き出す処理を `data/src/yamagoya_data/build.py` に加える（data-model.md の「バッチ」、「休業の状態」、「値の決め方」）
- [ ] T038 [US2] `build` に `--resume` と `--model <モデル>` を加え、`GEMINI_API_KEY` を記録にも出力にも書かない処理を `data/src/yamagoya_data/cli.py` に加え、`--resume`・`--model` と `GEMINI_API_KEY` を `AGENTS.md` に加える（contracts/cli.md）
- [ ] T039 [US2] `schema` で `data/schema/` の JSON Schema を作り直してコミットする

**Checkpoint**: US1 と US2 で、施設ごとに営業の判断に要る値が出典の意味のまま分かる

---

## Phase 5: User Story 3 - 値の出典と時点を確かめる (Priority: P3)

**Goal**: JSON のすべての値で、出典と取得日時が分かり、1つの項目の複数の値がそれぞれの出典とともに分かることを確かめる

**Independent Test**: 固定の記録で `build` し、出典から取れた値のすべてに出典と取得日時があること、1つの項目の複数の値がそれぞれの出典とともに残ることを `dataset.json` で確かめる（spec.md の US3 の受け入れシナリオ 1〜2）

### Tests for User Story 3

- [ ] T040 [P] [US3] 固定の記録と差し替えた LLM で `build` し、US3 の受け入れシナリオ 1〜2、`dataset.json` の出典付きの値と取り出した値と `status` のすべてが1つ以上の出典と取得日時を持つこと（SC-002）、取り出した値の出典がそのバッチの取得の記録の、最後に本文を返した URL と取得の日時に一致することを確かめるテストを `data/tests/integration/test_us3_provenance.py` に書く

**Checkpoint**: すべてのユーザー機能が独立に確かめられる

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: 文書と検証の仕上げ

- [ ] T041 [P] Install と Usage に、`data/` のセットアップと quickstart.md のコマンドを `README.md` に書く（Standard Readme の節だけを使う）
- [ ] T042 quickstart.md の1.を実行し、すべて成功し `data/schema/` に差分がないことを確かめる
- [ ] T043 quickstart.md の2.を、出典の規約の確認と公式サイトごとの規約と個人の氏名の確認を人が記録してから、実データで手で行い、期待する結果（SC-001 の収録率90%以上、SC-002、SC-003 の30件の照合、SC-004、SC-007）を確かめる。実データと出力はコミットしない（`specs/001-kanto-mountain-hut-dataset/quickstart.md`）

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 依存なし
- **Foundational (Phase 2)**: Setup のあと。すべてのユーザー機能を止める
- **User Stories (Phase 3+)**: Foundational のあと。下のユーザー機能の依存のとおり、優先度の順（P1 → P2 → P3）に進める
- **Polish (Phase 6)**: 進めるユーザー機能が終わったあと

### User Story Dependencies

- **User Story 1 (P1)**: Foundational のあと。ほかのユーザー機能に依存しない
- **User Story 2 (P2)**: `build.py` と `dataset.json` の型は US1 で作るので、US1 のあと
- **User Story 3 (P3)**: US2 の項目の出典を確かめるので、US2 のあと

### Within Each User Story

- テストを先に書き、失敗することを確かめてから実装する
- 型（`models.py`）→ 処理 → サブコマンド（`cli.py`）の順
- `cli.py`・`models.py`・`build.py`・`extraction.py`・`fetcher.py` を触るタスクは同じファイルなので、並行しない

### Parallel Opportunities

- Setup の T004〜T006
- Foundational のテスト T007〜T009（先に書いて失敗を確かめる）と、そのあとの T010・T011
- 各ユーザー機能のテスト（[P] の付いたもの）
- US1 の T019 と T020、US2 の T032 と T033

---

## Parallel Example: User Story 1

```bash
# US1 のテストをまとめて書く
Task: "data/tests/unit/test_moe_list.py"
Task: "data/tests/unit/test_inclusion.py"
Task: "data/tests/unit/test_evaluation.py"
Task: "data/tests/integration/test_us1_list.py"

# 別のファイルの実装を並行する
Task: "data/src/yamagoya_data/moe_list.py"
Task: "data/src/yamagoya_data/models.py の比較の一覧と出力の型"
```

## Parallel Example: User Story 2

```bash
Task: "data/tests/unit/test_masking.py"
Task: "data/tests/unit/test_quote_verification.py"
Task: "data/tests/unit/test_crawl.py"
Task: "data/tests/integration/test_us2_batch.py"
Task: "data/tests/integration/test_us2_build.py"

# 別のファイルの実装を並行する
Task: "data/src/yamagoya_data/models.py の構造解析の記録と FR-005 の項目の型"
Task: "data/src/yamagoya_data/llm.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1（Setup）と Phase 2（Foundational）を終える
2. Phase 3（US1）を終える
3. 固定の入力のテストで US1 を確かめる

### Incremental Delivery

AGENTS.md のとおり、実装の PR はユーザー機能ごとに分ける。

1. Setup と Foundational を1つの PR にする（共通の基盤）
2. US1 の PR（MVP）
3. US2 の PR
4. US3 の PR（テストだけ。Polish を含める）

出力の最終の形は contracts/dataset.md とする。ユーザー機能の PR ごとに、そのユーザー機能で出す項目をその形のとおりに出し、まだ出さない項目は出力にも JSON Schema にも含めない。`dataset.json` は US1 で施設の基本の項目を、US2 で FR-005 の項目を出し、US3 では変えない。`excluded.json` と `evaluation.json` は US1 で最終の形にする。

PR が400行を超える場合は、ユーザー機能をさらに小さな振る舞いに分けられないかを検討し、分けられなければ理由を PR の本文に書く。

### Parallel Team Strategy

ユーザー機能は US1 → US2 → US3 の順に依存するので、ユーザー機能ごとに担当を分けて並行には進めない。並行できるのは、上の Parallel Opportunities のタスクだけ。

---

## Notes

- [P] は、別のファイルで、未完了のタスクに依存しないもの
- [Story] は、タスクとユーザー機能の対応を示す
- 実データと API キーはコミットしない（テストの固定の入力は手で作る）
- 新しいサブコマンドや構成を加える PR では、同じ PR で `AGENTS.md` も更新する
- 設計書にない振る舞いを見つけたら、実装を進めずに spec の未決事項に書いて人間に確認する
