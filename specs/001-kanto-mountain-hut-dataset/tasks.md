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
- [ ] T002 `uv init` のアプリの構成で `data/` に `yamagoya-data` プロジェクトを作り、ビルドを uv_build、src レイアウト（`data/src/yamagoya_data/__init__.py`）にして、基盤で使う依存（pydantic、Typer、httpx、PyYAML、platformdirs）と dev 依存（Ruff、ty、pytest）を `data/pyproject.toml` に加え、`data/uv.lock` を作る。ほかの依存は、使うタスク（T020、T034、T035）で加える
- [ ] T003 Ruff（lint と format）、ty、pytest（`data/tests` を対象）の設定を `data/pyproject.toml` に書く
- [ ] T004 [P] uv のエコシステム（ディレクトリ `/data`）を `.github/dependabot.yml` に作る
- [ ] T005 [P] `.venv` とツールのキャッシュを無視する設定を `.gitignore` に書く
- [ ] T006 [P] `data/` の構成と、lint・format・型検査・テストのコマンド（quickstart.md の1.）を `AGENTS.md` に書く

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: すべてのユーザー機能が使う、設定・記録の型と読み書き・取得を作る

**⚠️ CRITICAL**: このフェーズが終わるまで、ユーザー機能の作業を始めない

- [ ] T007 [P] `YAMAGOYA_DATA_DIR` があればそれを、なければ platformdirs の置き場所を使うことを確かめるテストを `data/tests/unit/test_config.py` に書く
- [ ] T008 [P] YAML と JSON Lines の記録の読み書き、必須の項目が欠けた記録で止まること、タイムゾーンのない日時を受け付けないことを確かめるテストを `data/tests/unit/test_storage.py` に書く
- [ ] T009 [P] `MockTransport` で、`可` の URL だけを取得すること、robots.txt が許さない URL・規約で `可` でない URL・`可` でない転送先を見送ること、失敗、行わなかった確認の `未実施`、最後に本文を返した URL を確かめるテストを `data/tests/unit/test_fetcher.py` に書く
- [ ] T010 [P] `YAMAGOYA_DATA_DIR` と作業データの置き場所を `data/src/yamagoya_data/config.py` に作る（contracts/cli.md の環境変数）
- [ ] T011 [P] 共通の型を `data/src/yamagoya_data/models.py` に作る: 出典（data-model.md の 出典.URL、出典.種類、出典.取得した日時）、出典付きの値（data-model.md の 出典付きの値.値、出典付きの値.出典）、出典の規約の確認（data-model.md の 出典の規約の確認.サイト、出典の規約の確認.規約・ライセンス、出典の規約の確認.根拠、出典の規約の確認.取得の可否、出典の規約の確認.保存の可否、出典の規約の確認.robots.txt の URL、出典の規約の確認.robots.txt の判定、出典の規約の確認.確かめた日時）、候補（data-model.md の 候補.候補 ID、候補.名前・都県、候補.出典、候補.山域、候補.取り込んだ行）、施設（data-model.md の 施設.施設 ID、施設.候補 ID、施設.名前、施設.種別、施設.都県、施設.公式サイト、施設.規約の確認（LLM への送信の可否は省略できる形にし、必須かは T035 で確かめる）、施設.位置、施設.休業・廃業、施設.ほかの情報源で分かった廃業）、取得の記録（data-model.md の 取得の記録.取得 ID、取得の記録.施設 ID、取得の記録.URL、取得の記録.日時、取得の記録.結果、取得の記録.最後に本文を返した URL、取得の記録.原文の置き場所、取得の記録.確認）
- [ ] T012 記録（人が書く YAML、機械が書く JSON Lines）と原文の読み書き（contracts/cli.md の記録のパス、data-model.md の冒頭の記録の形）、必須の項目が欠けた記録での停止を `data/src/yamagoya_data/storage.py` に作る（data-model.md の冒頭）
- [ ] T013 Typer のアプリと、終了コード（0・1・2）と標準エラーへの理由の出力を `data/src/yamagoya_data/cli.py` に作り、コマンド `yamagoya-data` の入口を `yamagoya_data.cli:app` として `data/pyproject.toml` に登録する（contracts/cli.md）
- [ ] T014 取得を `data/src/yamagoya_data/fetcher.py` に作る: 差し替えられる httpx のクライアント、urllib.robotparser による robots.txt の判定、手動の転送（転送先も施設の `可` の URL で robots.txt が許すときだけ追う）、同じホストへの5秒の間隔、取得の記録の書き出し（data-model.md の 取得の記録.結果、取得の記録.確認、施設.規約の確認）
- [ ] T015 `fetch [--facility <ID>]` を `data/src/yamagoya_data/cli.py` に加え、`AGENTS.md` にも加える（contracts/cli.md）

**Checkpoint**: 記録を読み書きでき、公式サイトを規約と robots.txt の範囲で取得できる

---

## Phase 3: User Story 1 - 関東の山小屋の一覧を見る (Priority: P1) 🎯 MVP

**Goal**: 規約で使える公式サイトを持つ関東の施設を、名前・種別・都県・山域・位置・休業・廃業とともに1施設1件で出力し、収録しなかった施設を理由ごとに数え、比較の一覧で収録率を出す

**Independent Test**: 固定の記録で `build` し、施設ごとに名前・都県があり、位置は値か空の配列であること、関東の外の施設とテント場だけの候補が `dataset.json`・`excluded.json`・`found` のどれにも入らないこと、公式サイトのない関東の施設と規約で使えない関東の施設が入らず `excluded.json` に理由付きで載ることを確かめる（spec.md の US1 の受け入れシナリオ 1〜6）

### Tests for User Story 1

- [ ] T016 [P] [US1] 関東と関東の外の行を含む固定の PDF から、関東の行だけを候補にし、山域を書かれたまま持ち、同じ行を二重に取り込まないこと、候補の出典が `--url` と `--retrieved-at` になること、URL のサイトの出典の規約の確認がないか使えないときに止まることを確かめるテストを `data/tests/unit/test_moe_list.py` に書く（固定の PDF は `data/tests/fixtures/` に置く）
- [ ] T017 [P] [US1] 見つけた施設の数え方（施設の記録を1件と数え、複数の候補をまとめた施設も1件、休業・廃業の施設を含め、関東の外の施設は数えない。テント場だけの施設など種別が営業小屋・避難小屋でないものは施設の記録にならないので数えない）、使えない出典を除くこと（候補の値を加えてから除き、代表の名前を繰り上げ、記録の `廃業` の出典がすべて除かれた施設を「廃業の根拠が得られない」にし、同じホストで robots.txt の判定が URL ごとに違う出典を区別し、除いたあとの都県で関東を判定し、出典がすべて除かれた値を捨て、名前・種別・都県が残らない施設と出典の規約の確認がない出典で止まる）、関東の判定（都県のどれかが関東の1都6県）、使える URL（最新の取得が `成功`。`見送り（robots.txt）`・`見送り（転送先）` なら使えず、取得の記録がないか最新が `失敗`・`見送り（規約）` の `可` の URL で止まる）、収録しない理由の順（公式サイトがない → 規約で使えない → 廃業の根拠が得られない）、`build` が止まる条件、理由ごとの件数と割合（件数0の理由も出し、施設が1件もなければ `ratio` が `null`）を、空の入力・関東の外の施設・施設にまとめていないテント場だけの候補・複数の候補をまとめた施設・休業と廃業の施設を含む固定の入力と期待する件数で確かめるテストを `data/tests/unit/test_inclusion.py` に書く
- [ ] T018 [P] [US1] 分母・収録数・漏れた施設の数え方（「廃業の根拠が得られない」で収録しなかった施設も、公式に確かめた廃業がなければ分母と漏れた施設に入ること、使えない出典だけが示す廃業は使わないこと、使える出典を持つ行がない比較 ID と、使えない出典を除くと関東の都県が残らない施設の比較 ID と、施設 ID がなく使える行の都県が新潟県だけになった比較 ID を分母に入れないこと、比較の一覧の行の出典に確認がなければ止まること、施設 ID のない比較 ID の公式に確かめた廃業に公式サイトの出典があれば止まること）と、`対象` なのに施設 ID も公式サイトの確認もない比較 ID で止まることを確かめるテストを `data/tests/unit/test_evaluation.py` に書く
- [ ] T019 [P] [US1] 固定の記録と取得の記録で `import-moe-list`・`build`・`evaluate` を実行し、US1 の受け入れシナリオ 1〜6（5. は管理する自治体の施設だけのページを公式サイトとし、施設の規約の確認で使える場合）、位置が複数あり1つだけが指定した範囲に入る施設を、出力の位置だけで1件として挙げられること（SC-005）、公式サイトの出典が robots.txt に拒否された URL なら使わず、取得と原文の保存が `可` で robots.txt を確かめていない URL なら止まること、規約で `可` でなく robots.txt の確認が `未実施` の URL だけの施設は止まらずに「公式サイトが規約で使えない」で `excluded.json` に載ること、出力の `dataset.json`・`excluded.json`・`evaluation.json` が出力の型（`models.py`）で読み直せることと、`dataset.json` と `dataset.csv` が T021 の US1 の項目（`dataset.csv` は値の列）だけを持ち、FR-005 の項目を持たないことを確かめるテストを `data/tests/integration/test_us1_list.py` に書く

### Implementation for User Story 1

- [ ] T020 [P] [US1] 環境省の一覧表の PDF を pypdf で読み、関東の行を候補にする処理を `data/src/yamagoya_data/moe_list.py` に作り、pypdf を `data/pyproject.toml` に加える（contracts/cli.md の `import-moe-list`、data-model.md の 候補.候補 ID、候補.名前・都県、候補.山域、候補.取り込んだ行、候補.出典）
- [ ] T021 [P] [US1] 比較の一覧の行（data-model.md の 比較の一覧.名前、比較の一覧.都県、比較の一覧.出典、比較の一覧.比較 ID）と比較 ID ごとの判断（data-model.md の 比較の一覧.対象か、比較の一覧.施設 ID、比較の一覧.公式サイトの確認、比較の一覧.公式に確かめた廃業）と、出力の `dataset.json`・`excluded.json`・`evaluation.json` の型を `data/src/yamagoya_data/models.py` に加える（contracts/dataset.md）。`dataset.json` の型は US1 の項目（`schema_version`、`generated_at`、施設の `id`、`names`、`type`、`prefectures`、`mountain_areas`、`positions`、`status_tags`）だけにし、FR-005 の項目は US2 で加えるまで型にも JSON Schema にも含めない（空の配列は `取れなかった` を意味するので、空の配列で代わりにしない）。`excluded.json` と `evaluation.json` は contracts/dataset.md の形のとおりにする
- [ ] T022 [US1] `import-moe-list <PDF> --url <URL> --retrieved-at <日時>` を `data/src/yamagoya_data/cli.py` に加える（contracts/cli.md）
- [ ] T023 [US1] 関東の判定、使える URL、収録しない理由、見つけた施設の数と理由ごとの件数・割合を `data/src/yamagoya_data/inclusion.py` に作る（data-model.md の「収録するか」、施設.公式サイト、施設.規約の確認、施設.休業・廃業、施設.ほかの情報源で分かった廃業、spec.md の FR-001c）
- [ ] T024 [US1] 施設に候補の名前・都県・山域を候補の出典付きで加え（data-model.md の 施設.候補 ID）、`休業`・`廃業` を出典付きのタグにして（data-model.md の 施設.休業・廃業、spec.md の FR-007c）、収録する施設を `dataset.json`・`dataset.csv`・`excluded.json` に書き出す処理を `data/src/yamagoya_data/build.py` に作る。判定と書き出しの前に、施設と候補の出典付きの値から使えない出典を除く。`dataset.json` は T021 の US1 の項目を、`dataset.csv` はその値の列を書き出す（data-model.md の「収録するか」、候補.出典、施設.規約の確認、取得の記録.確認、出典の規約の確認、施設.位置）
- [ ] T025 [US1] `build [--output-dir <DIR>]` を `data/src/yamagoya_data/cli.py` に加え、`import-moe-list`・`build` を `AGENTS.md` に加える（contracts/cli.md）
- [ ] T026 [US1] 分母・収録数・収録率・漏れた施設の計算を `data/src/yamagoya_data/evaluation.py` に作り、`evaluate [--dataset-dir <DIR>] [--output <PATH>]` を `data/src/yamagoya_data/cli.py` に加えて `AGENTS.md` にも加える（分母は、使える出典を持つ行があり、施設 ID があれば候補の値を加えて使えない出典を除いたあとの都県に、なければ使える出典を持つ行の都県に関東が残り、`対象` で、公式サイトが使え、公式に確かめた廃業がない比較 ID とし、施設の収録の判定全体は使わない。比較の一覧の行の出典に確認がなければ止まる。contracts/dataset.md の `evaluation.json`、data-model.md の 比較の一覧.公式サイトの確認、比較の一覧.公式に確かめた廃業）
- [ ] T027 [US1] `schema [--output-dir <DIR>]` を `data/src/yamagoya_data/cli.py` に加え、生成した JSON Schema を `data/schema/` にコミットし、`schema` と JSON Schema の差分の確かめ方（quickstart.md の1.）を `AGENTS.md` に加える（contracts/cli.md）

**Checkpoint**: US1 だけで、関東の山小屋の一覧と収録しなかった施設の記録、収録率が出る

---

## Phase 4: User Story 2 - 行きたい日に営業しているかを確かめる (Priority: P2)

**Goal**: 公式サイトの本文から FR-005 の項目の値と引用を Gemini で取り出し、本文で裏づけられない値を捨てて、データセットに営業期間・宿泊・予約の要否・公式サイト・予約のリンクを加え、指定した日の営業を判定できるようにする

**Independent Test**: 固定の本文と差し替えた LLM の応答で `extract` と `build` をし、各項目の値が本文と一致すること、`取れなかった`（空の配列）と `なし（明示）` が分かれること、指定した日の営業が data-model.md の規則どおりに決まることを確かめる（spec.md の US2 の受け入れシナリオ 1〜5）

### Tests for User Story 2

- [ ] T028 [P] [US2] 電話番号とメールアドレスを伏せることを確かめるテストを `data/tests/unit/test_masking.py` に書く
- [ ] T029 [P] [US2] 引用の照合（NFKC 正規化と空白の除去、決まった表記、営業を表す語に結びつく期間、`予約受付` に結びつく期間を捨てる、値を捨てる場合と構造だけを捨てる場合の境界（本文どおりの引用で期間の構造だけが表記と合わない値は構造だけを捨てる）、項目を表す語への結びつき（「日帰り利用は予約不要。宿泊は要予約。」から「予約不要」を捨てる、予約を表す語のないリンクを捨てる）、休業日の表記があるのに休業日がない値と「水曜と祝日」で `complete` が真の値と「水曜・木曜定休」に `wed` だけの値の構造を捨てること、本文に「7月は水曜定休」があるのに営業期間の引用から漏れた値の構造を捨てること、営業期間に結びつかない年（「2025年の営業は終了。2026年の予約受付は4月から。」）を `null` にすること、条件、`weekdays` が引用にない曜日を持つ場合、`href` の解決、PDF の URL、予約のリンクの `なし（明示）` を URL なしで照合すること）を確かめるテストを `data/tests/unit/test_quote_verification.py` に書く
- [ ] T030 [P] [US2] 指定した日の営業の判定（全体の手順 1〜7 と値ごとの判定 1〜7 の各分岐。`値あり` の値がない場合、「2027年の営業期間はありません」の `なし（明示）` だけなら休み、別の URL の「2027年7月1日〜8月31日営業」と並べば `要確認` になる場合、年の書かれていない「7月1日〜8月31日営業」と並べば `要確認`（年の記載なし）になる場合、同じ結果で理由が違う値が複数ある場合、「水曜と祝日は休業」のように `complete` が偽の休業日、`営業` の理由、「水曜定休（祝日は営業）」で `complete` が偽の値では水曜も `要確認` になること、日付（`day`）の開始日と終了日、「2027年12月20日〜2028年1月10日」のように両端に年が書かれた年をまたぐ期間の内外（2027年12月25日と2028年1月5日が営業）、`year` が2027で「夏季は7月1日〜8月31日、年末年始は2027年12月20日〜2028年1月10日」の値で2028年7月15日が営業期間の外になること、年の書かれていない年をまたぐ期間と「2027年度の営業は12月20日〜2028年1月10日」のように片端にだけ年がある期間が構造なしになること、「6月1日〜7月31日と7月下旬〜9月30日」のように重なる期間で7月25日が営業になること、「2027年7月1日〜8月31日営業、7月は水曜定休」で7月の水曜が休み・8月の水曜が営業になること、範囲のない条件「天候により休業する場合あり」が判定に使われず営業になり、「6月下旬〜10月下旬（11月は天候により延長）」で11月15日が `要確認`（条件）になることを含む）を確かめるテストを `data/tests/unit/test_periods.py` に書く
- [ ] T031 [P] [US2] 差し替えた LLM で、送信の可否が記録されていない取得で止まること、送信が `可` でない取得と氏名が載っている取得の `見送り`、氏名を確かめていない取得を一覧で示して抽出の記録を残さず、氏名を確かめたあとの実行で抽出すること、抽出済みの取得を飛ばすこと、API の上限で止まり次の実行で続きから再開することを確かめるテストを `data/tests/integration/test_us2_extract.py` に書く
- [ ] T032 [P] [US2] 固定の HTTP の応答（`MockTransport`）と差し替えた LLM の応答で `fetch` → `extract` → `build` を通し、US2 の受け入れシナリオ 1〜5（営業期間・宿泊・予約の要否・公式サイト・予約のリンクが出典付きで出ること、`取れなかった` と `なし（明示）`、予約のリンクの `なし（明示）` が `url` を `null` にし CSV に URL を付けないこと）、抽出のない取得で止まること、`<a href="/reserve">Web予約</a>` のように URL が本文に現れない相対リンクが、最後に本文を返した URL で解決した予約のリンクとして出ること、同じ `Web予約` の文字列で異なる URL を指すリンクが2つある値を捨てること、取得し直すと新しい値に変わること（FR-013）、別の URL の食い違う値が残ること（FR-009）、転送元と最後に本文を返した URL で LLM への送信の可否が違う場合に最後の URL で決まること、成功のあとに転送先が使えなくなり最新の取得が `見送り（転送先）` になった URL の値を出さないこと、転送先の取得・保存の可否を取り消して取得し直さずに `build` しても、その転送先から得た値を出さないこと、出力が出力の型（`models.py`）で読み直せることと、`dataset.csv` に FR-005 の項目の値の列が加わることを確かめるテストを `data/tests/integration/test_us2_build.py` に書く

### Implementation for User Story 2

- [ ] T033 [P] [US2] 施設の個人情報の確認（data-model.md の 施設.個人情報の確認）、抽出の記録（data-model.md の 抽出の記録.取得 ID、抽出の記録.抽出したか、抽出の記録.状態、抽出の記録.原文、抽出の記録.引用、抽出の記録.適用される年、抽出の記録.営業期間の構造）の型と、出力の `dataset.json` の施設に加える FR-005 の項目（`business_period`、`lodging`、`reservation_required`、`official_site`、`booking_links`。`condition` と `closed_days` の形は contracts/dataset.md）の型を `data/src/yamagoya_data/models.py` に加える
- [ ] T034 [P] [US2] google-genai の構造化出力で値と引用を受け取る窓口を、テストで差し替えられる形で `data/src/yamagoya_data/llm.py` に作り、API の上限を止まる理由として返す。google-genai を `data/pyproject.toml` に加える（research.md の3.）
- [ ] T035 [US2] 抽出を `data/src/yamagoya_data/extraction.py` に作る: `build` が使う取得のうち抽出の記録がないものを選び、最後に本文を返した URL の LLM への送信の可否と、本文のハッシュに対する個人の氏名の確認で、送る・`見送り` の記録を残す・記録を残さずに一覧で示す、のどれかに分け、送信の可否が記録されていなければ止まる（data-model.md の 施設.規約の確認、施設.個人情報の確認、「抽出の記録」）、送る前に電話番号とメールアドレスを伏せる（research.md の4.）。HTML の予約のリンクの URL は、LLM の応答ではなく、引用を含む `a` 要素の `href` からプログラムで決める（data-model.md の「引用の照合」）。HTML の本文は selectolax で、PDF の本文は pypdf で取り出し、selectolax を `data/pyproject.toml` に加える
- [ ] T036 [US2] 引用の照合と決まった表記の一覧を `data/src/yamagoya_data/extraction.py` に作る（data-model.md の「引用の照合」）
- [ ] T037 [US2] `extract [--facility <ID>] [--model <モデル>]` を `data/src/yamagoya_data/cli.py` に加え、`GEMINI_API_KEY` を記録にも出力にも書かない。`extract` と `GEMINI_API_KEY` を `AGENTS.md` に加える（contracts/cli.md）
- [ ] T038 [US2] 使える URL ごとの最新の取得（`成功`）の抽出から FR-005 の項目を作り、抽出した値の出典をその取得の最後に本文を返した URL と取得の日時にし、公式サイトの項目を使える URL から作り、食い違う値をすべて持ち、抽出のない取得で止まる処理を `data/src/yamagoya_data/build.py` に加え、`dataset.json` と `dataset.csv` の値の列に書き出す（data-model.md の「値の決め方」）
- [ ] T039 [US2] 出力の施設（`dataset.json` の `facilities[]` の1件）と指定した日から `営業`・`休み`・`要確認` と理由を決める判定を `data/src/yamagoya_data/periods.py` に作る（data-model.md の「指定した日の営業」）
- [ ] T040 [US2] `schema` で `data/schema/` の JSON Schema を作り直してコミットする

**Checkpoint**: US1 と US2 で、施設ごとに営業の判断に要る値が出典の意味のまま分かる

---

## Phase 5: User Story 3 - 値の出典と時点を確かめる (Priority: P3)

**Goal**: すべての値の出典と取得日時を、JSON に加えて CSV でも読めるようにし、出典どうしの食い違いを出典ごとに示す

**Independent Test**: 固定の記録で `build` し、出典から取れた値のすべてに出典と取得日時があること、出典の違う食い違う値がそれぞれの出典とともに残ること、CSV の出典の列が値と同じ順であることを確かめる（spec.md の US3 の受け入れシナリオ 1〜2）

### Tests for User Story 3

- [ ] T041 [P] [US3] 固定の記録で `build` し、US3 の受け入れシナリオ 1〜2、採用した取得・抽出の記録の値がすべて、その取得の最後に本文を返した URL と取得日時を出典として出力に出ること（SC-002）、`dataset.csv` の列の構成（施設の項目だけで、`id` は値の列だけ）と出典の列（`URL（取得日時）` を `、` でつなぎ、値ごとに ` / ` でつなぐ）と、出力が出力の型（`models.py`）で読み直せることを確かめるテストを `data/tests/integration/test_us3_provenance.py` に書く

### Implementation for User Story 3

- [ ] T042 [US3] `dataset.csv` に、`facilities` の施設の項目のうち `id` を除くものの出典の列を、値の列と同じ順で加える処理を `data/src/yamagoya_data/build.py` に加える（contracts/dataset.md の `dataset.csv`、data-model.md の 出典付きの値.出典）

**Checkpoint**: すべてのユーザー機能が独立に動く

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: 文書と検証の仕上げ

- [ ] T043 [P] Install と Usage に、`data/` のセットアップと quickstart.md のコマンドを `README.md` に書く（Standard Readme の節だけを使う）
- [ ] T044 quickstart.md の1.を実行し、すべて成功し `data/schema/` に差分がないことを確かめる
- [ ] T045 quickstart.md の2.を、出典の規約の確認と施設の規約の確認を取得の前に人が記録してから、実データで手で行い、期待する結果（SC-001 の収録率90%以上、SC-002、SC-003 の30件の照合、SC-004、SC-007）を確かめる。実データと出力はコミットしない（`specs/001-kanto-mountain-hut-dataset/quickstart.md`）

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
- **User Story 3 (P3)**: US2 の項目を含む `dataset.csv` に出典の列を加えるので、US2 のあと

### Within Each User Story

- テストを先に書き、失敗することを確かめてから実装する
- 型（`models.py`）→ 処理 → サブコマンド（`cli.py`）の順
- `cli.py`・`models.py`・`build.py` を触るタスクは同じファイルなので、並行しない

### Parallel Opportunities

- Setup の T004〜T006
- Foundational のテスト T007〜T009（先に書いて失敗を確かめる）と、そのあとの T010・T011
- 各ユーザー機能のテスト（[P] の付いたもの）
- US1 の T020 と T021、US2 の T033 と T034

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
Task: "data/tests/unit/test_periods.py"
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
4. US3 の PR（Polish を含める）

出力の最終の形は contracts/dataset.md とする。ユーザー機能の PR ごとに、そのユーザー機能で出す項目をその形のとおりに出し、まだ出さない項目は出力にも JSON Schema にも含めない。`dataset.json` は US1 で施設の基本の項目を、US2 で FR-005 の項目を出し、US3 では変えない。`dataset.csv` は US1・US2 で値の列を、US3 で出典の列を加える。`excluded.json` と `evaluation.json` は US1 で最終の形にする。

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
