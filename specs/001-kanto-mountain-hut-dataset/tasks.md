---

description: "Task list for 関東の山小屋データセット"
---

# Tasks: 関東の山小屋データセット

**Input**: Design documents from `specs/001-kanto-mountain-hut-dataset/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md

**Tests**: constitution IV と quickstart.md の1.が、受け入れシナリオを固定の入力で確かめるテストを求めるので、テストを含める。取得と LLM（Workers AI）の呼び出しは httpx の `MockTransport`、間隔は差し替えた時計で、外部に接続しない。テストはこのリポジトリのロジックだけを対象にし、ライブラリの振る舞いは確かめない（AGENTS.md）。

**Organization**: ユーザー機能ごとに分け、それぞれを独立に実装・確認できるようにする。

## Format: `[ID] [P?] [Story] Description`

- **[P]**: 別のファイルで、未完了のタスクに依存しないので、並行して進められる
- **[Story]**: タスクが属するユーザー機能（US1、US2）

## Path Conventions

plan.md の Source Code のとおり、`data/` の Python プロジェクトに置く。ソースは `data/src/yamagoya_data/`、テストは `data/tests/`。

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: ランタイムと `data/` のプロジェクトを用意する

- [x] T001 Python 3.15 と uv を固定する `mise.toml` をリポジトリのルートに作る
- [x] T002 `uv init` のアプリの構成で `data/` に `yamagoya-data` プロジェクトを作り、ビルドを uv_build、src レイアウト（`data/src/yamagoya_data/__init__.py`）にして、記録と取得で使う依存（pydantic、Typer、httpx、PyYAML、platformdirs）と dev 依存（Ruff、ty、pytest）を `data/pyproject.toml` に加え、`data/uv.lock` を作る。ほかの依存は、使うタスク（T018）で加える
- [x] T003 Ruff（lint と format）、ty、pytest（`data/tests` を対象）の設定を `data/pyproject.toml` に書く
- [x] T004 [P] uv のエコシステム（ディレクトリ `/data`）を `.github/dependabot.yml` に作る
- [x] T005 [P] `.venv` とツールのキャッシュを無視する設定を `.gitignore` に書く
- [x] T006 [P] `data/` の構成と、lint・format・型検査・テストのコマンド（quickstart.md の1.）を `AGENTS.md` に書く

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: すべてのユーザー機能が使う、設定・記録の型と読み書き・取得（1つの URL とホストごとの並行）・構造解析の共通部分（本文の取り出し、伏せ字、引用の照合、度分秒の変換、LLM の窓口と間隔と応答の検証）を作る

**⚠️ CRITICAL**: このフェーズが終わるまで、ユーザー機能の作業を始めない

- [ ] T007 [P] `YAMAGOYA_DATA_DIR` があればそれを、なければ platformdirs の置き場所を使うことを確かめるテストを `data/tests/unit/test_config.py` に書く
- [ ] T008 [P] YAML と JSON Lines の記録の読み書き、必須の項目が欠けた記録で止まること（規約の確認がない施設、種別のない施設の記録を含む）、公式サイトの URL が同じ施設の記録が2つあれば止まること、タイムゾーンのない日時を受け付けないことを確かめるテストを `data/tests/unit/test_storage.py` に書く
- [ ] T009 [P] `MockTransport` で、1つの URL の取得について、robots.txt が許さない URL を取得せずに `見送り（robots.txt）` にすること、robots.txt の応答が 4xx ならすべて許すこと、robots.txt の応答が 5xx か届かなければ1回だけやり直し、それでもだめなら URL を取得せずに `失敗` にすること、転送を呼び出し側が許す範囲の中で robots.txt が許すときだけ追い、範囲の外への転送を `対象外`、robots.txt が許さない転送先を `見送り（robots.txt）` にすること、HTML・PDF の応答を `成功`、それ以外の種類を `対象外` にすること、5xx の応答か届かない取得を1回だけやり直し、やり直しで成功すれば `成功`、だめなら `失敗` にすること、4xx の応答をやり直さずに `失敗` にすること、公式サイトの範囲の判定（スキームを問わず、公式サイトの URL が `/` か `index.*` で終われば末尾のファイル名を除いたディレクトリで比べ、ほかのファイル名で終われば、そのページだけとし、`https://hut.example.jp/hut/index.html` と `https://hut.example.jp/hut/` の範囲に `http://hut.example.jp/hut/price.html` が入り、`https://example.lg.jp/huts/alpha.html` の範囲に `https://example.lg.jp/huts/beta.html` が入らず、`https://hut.example.jp/other/` と別のホストが入らないこと）、最後に本文を返した URL、同じホストへの要求（robots.txt とやり直しを含む）が5秒以上空くこと、ホストごとの並行で、ホストが違う処理が同時に進み、同時に進むホストが8つまでで、同じホストの処理が順に進むこと（差し替えた時計で）を確かめるテストを `data/tests/unit/test_fetcher.py` に書く
- [ ] T010 [P] 電話番号とメールアドレスを伏せること（半角と全角の数字、ハイフンに似た文字・空白・括弧の区切り、区切りのない番号、`+81` で始まる番号、全角の文字を含むメールアドレス）と、伏せていない部分が元の本文のままであることと、年月日・料金・標高などの数字の並びを伏せないことを確かめるテストを `data/tests/unit/test_masking.py` に書く
- [ ] T011 [P] 引用の照合（伏せたあとの本文と比べること、NFKC 正規化と空白の除去、引用が値のページの本文にない値と、値のページが渡した取得のページでない値を捨てること、休業する年と営業期間の構造の年・月・日と位置の度・分・秒のどれかが引用の数にない値を捨てること、引用の「2026」の中の「6」を月の6と見なさないこと、和暦の年を引用の中の和暦の数（「令和9年」の9）で確かめ、数が1の年を引用の「元」（「令和元年」）でも確かめること、通年が真の値を、引用に「通年」か「年中」があるか、期間が空で、休業日の曜日を持ち、曜日が引用の休業日のすべてを表す場合だけ残すこと（悪天候や臨時の休みだけの値は捨てること）、「36.5」の小数と「35度12分34.5秒」の度・分・秒を引用の数として読むこと、候補の名前・都県・山域をその文字列を、種別を書かれた文字列を引用として確かめること）と、リンクの URL の確かめ（予約のリンクの URL のスキームが `http` か `https` でなければ `mailto:`・`tel:` を含めて捨てること、HTML では `<a href="/reserve">Web予約</a>` の相対リンクをページの URL で解決したもののどれかと同じ URL を残し、どれとも同じでない URL を捨てること、PDF では URL が本文になければ捨てること）と、度・分・秒を「度 ＋ 分÷60 ＋ 秒÷3600」（持たない分・秒は0）で10進の度に直すことと、令和と平成の年を西暦に直すこと（元年を1とし、令和元年を2019にする）を確かめるテストを `data/tests/unit/test_quote_verification.py` に書く
- [ ] T012 [P] `MockTransport` で、LLM への要求が、`CLOUDFLARE_ACCOUNT_ID` を入れた Workers AI の OpenAI 互換の窓口の URL に、`CLOUDFLARE_API_TOKEN` を `Authorization: Bearer` に付け、指定したモデル（既定は `@cf/google/gemma-4-26b-a4b-it`）と、呼び出し側が渡すモデルの JSON Schema を `response_format` に入れて送られること、並行して呼ばれても、前の要求から 60 / `--rpm` 秒以上空いて送られること（差し替えた時計で）、応答が 5xx か届かないか、JSON でないか呼び出し側のモデルに合わなければ1回だけやり直し、やり直しで合えば値を返し、それでもだめなときと、本文がモデルの文脈を超えたときは失敗を返すこと、無料枠の上限の応答を止まる理由として返すこと（文脈を超えたときと上限の応答がどの応答かは、実装のときに Workers AI の文書で決める）、止まる理由と失敗の理由にアカウント ID と API トークンが含まれないことを確かめるテストを `data/tests/unit/test_llm.py` に書く
- [ ] T013 [P] `YAMAGOYA_DATA_DIR` と作業データの置き場所、`CLOUDFLARE_ACCOUNT_ID` と `CLOUDFLARE_API_TOKEN` の読み込みを `data/src/yamagoya_data/config.py` に作る（contracts/cli.md の環境変数）
- [ ] T014 [P] 共通の型を `data/src/yamagoya_data/models.py` に作る: 出典（data-model.md の 出典の URL と取得した日時）、出典の規約の確認（data-model.md の 出典の規約の確認.サイト、出典の規約の確認.規約・ライセンス、出典の規約の確認.根拠、出典の規約の確認.使えるか、出典の規約の確認.確かめた日時）、候補（data-model.md の 候補.候補 ID、候補.名前、候補.都県、候補.出典、候補.公式サイトの URL、候補.山域、候補.位置、候補.取り込んだページ）、施設（data-model.md の 施設.施設 ID、施設.種別、施設.公式サイト、施設.規約の確認、施設.廃業）、取得の記録（data-model.md の 取得の記録.取得 ID、取得の記録.施設 ID、取得の記録.URL、取得の記録.日時、取得の記録.結果、取得の記録.最後に本文を返した URL、取得の記録.原文の置き場所）、照合する値（data-model.md の 構造解析の記録.引用、構造解析の記録.ページ、構造解析の記録.休業する年（元号を含む）、構造解析の記録.緯度・経度、構造解析の記録.営業期間の構造のうち期間の端の年と通年か）
- [ ] T015 記録（人が書く YAML、機械が書く JSON Lines）と原文の読み書き（contracts/cli.md の記録のパス、data-model.md の冒頭の記録の形）、必須の項目が欠けた記録と、公式サイトの URL が同じ施設の記録が2つあることでの停止を `data/src/yamagoya_data/storage.py` に作る（data-model.md の冒頭、「施設」）
- [ ] T016 Typer のアプリと、終了コード（0・1・2）と標準エラーへの理由の出力を `data/src/yamagoya_data/cli.py` に作り、コマンド `yamagoya-data` の入口を `yamagoya_data.cli:app` として `data/pyproject.toml` に登録する（contracts/cli.md）
- [ ] T017 取得を `data/src/yamagoya_data/fetcher.py` に作る: 差し替えられる httpx の `AsyncClient`、urllib.robotparser による robots.txt の判定（応答が 4xx ならすべて許し、5xx か届かなければ1回やり直して、だめなら `失敗`）、手動の転送（呼び出し側が許す範囲の中で robots.txt が許すときだけ追う）、5xx か届かない取得の1回のやり直し（4xx はやり直さない）、公式サイトの範囲の判定（data-model.md の「取得の記録」）、同じホストへの5秒の間隔、取得の結果と最後に本文を返した URL（data-model.md の 取得の記録.結果、取得の記録.最後に本文を返した URL）、ホストが違う処理を同時に8ホストまで進め、同じホストの処理を順に進める並行の仕組み（data-model.md の「バッチ」「取得の記録」）
- [ ] T018 [P] 構造解析の共通部分を `data/src/yamagoya_data/extraction.py` に作る: HTML の本文を `a` 要素の文字列と解決した `href` を含めて selectolax（`selectolax.lexbor`）で、PDF の本文を pypdf で取り出すこと、電話番号とメールアドレスを、1文字ずつ NFKC 正規化した本文で探して元の本文で伏せること（research.md の5.、data-model.md の「構造解析の記録」）、引用の照合（伏せたあとの本文で、引用が値のページの本文にあること、値の数が引用の数にあること、通年の値の引用が通年を表すこと）と、リンクの URL が値のページの `a` 要素の解決した `href` か PDF の本文にあることの確かめ（data-model.md の「引用の照合」）、度・分・秒を10進の度に直すことと、和暦の年を西暦に直すこと（data-model.md の「値の決め方」）。selectolax と pypdf を `data/pyproject.toml` に加える
- [ ] T019 [P] Workers AI の OpenAI 互換の REST の窓口に、httpx の `AsyncClient` で、ページの URL を付けた本文と、呼び出し側が渡す pydantic のモデルの JSON Schema を `response_format`（`{"type": "json_schema", ...}`）に入れて POST し、応答をそのモデルで検証して返す窓口を、クライアントを差し替えられる形で `data/src/yamagoya_data/llm.py` に作る。アカウント ID と API トークンは config から受け取り、記録・ログ・止まる理由に書かない。応答が 5xx か届かないか、形に合わなければ1回だけやり直し、それでもだめなときと、本文がモデルの文脈を超えたときは失敗を返す。要求を前の要求から 60 / `--rpm` 秒以上空けて送り、無料枠の上限を止まる理由として返す。既定のモデルは `@cf/google/gemma-4-26b-a4b-it` にする。新しい依存は加えない（research.md の3.と4.、data-model.md の「構造解析の記録」）

**Checkpoint**: 記録を読み書きでき、URL を robots.txt の範囲でホストごとに並行して取得でき、本文を伏せて LLM に送り、受け取った値を引用で照合して位置を10進の度に直せる

---

## Phase 3: User Story 1 - 関東の山小屋の一覧を見る (Priority: P1) 🎯 MVP

**Goal**: 環境省の一覧表と都県・市町村の一覧から候補を作り、公式サイトの URL が同じ候補を1つの施設にまとめ、規約で使える公式サイトを持つ関東の施設を、名前・種別・都県・山域・位置と施設ごとの出典の一覧とともに1施設1件で出力し、収録しなかった施設を理由付きで一覧にし、比較の一覧で収録率を出す

**Independent Test**: 固定の記録と `MockTransport` と差し替えた LLM で `import-list`・`build` し、施設ごとに名前・都県があり、位置は値か `null` であること、値の `url` が施設の `sources` にあること、公式サイトの URL が同じ候補が1施設になること、関東の外の施設が `dataset.json`・`excluded.json`・`found` のどれにも入らないこと、公式サイトのない候補、規約で使えない施設、robots.txt が公式サイトの URL を許さない施設、廃業の施設が入らず `excluded.json` に理由付きで載ることを確かめる（spec.md の US1 の受け入れシナリオ 1〜8）

US1 の山域と位置は、一覧の候補の値だけで出す。山域は US2 でも候補の値だけにする（FR-002b）。公式サイトの構造解析の位置は US2 で加え、候補の値より優先する。

### Tests for User Story 1

- [ ] T020 [P] [US1] `MockTransport` と差し替えた LLM で、固定の一覧のページ（都県・市町村の一覧の HTML と、環境省の一覧表を模した PDF）を取り込み、施設ごとに名前・都県・山域を書かれたままの候補にし、種別を候補に持たないこと、公式サイトの URL をリンクの `href` で確かめ、10進と度分秒の位置を10進の度に直して候補の位置にすること、環境省の一覧表を模した複数ページの PDF をページごとに LLM に送り、値の引用をそのページの本文で照合すること、途中のページで API の上限に当たると候補を書かずに止まること、ページの本文にない値を捨て、名前が捨てられた施設を候補にしないこと、都県が書かれていない施設も候補にすること、候補の出典が `--url` と取得した日時になること、LLM に送る本文の電話番号とメールアドレスが伏せてあること、同じ URL で同じハッシュのページを LLM に送らずに取り込まないこと、同じ URL でハッシュが違うページを取り込むと、その URL の前の候補がすべて新しい候補に置き換わり、ほかの一覧の候補が残ること、正規化した名前が同じ前の候補と新しい候補がどちらも1つだけのとき、新しい候補が前の候補の候補 ID を引き継ぎ、一覧にリンクがなければ人が書き加えた公式サイトの URL を引き継ぎ、リンクがあれば一覧の URL になること、名前が同じ候補が複数ある新しい候補と対応のない新しい候補が、残った候補と捨てた候補の ID の最大の次から ID を受け取ること、URL のサイトの出典の規約の確認がないか `使えない` とき、robots.txt が URL を許さないとき、取得が `成功` でないとき、LLM の要求が失敗したときに、候補を書かずに止まること、取り込み直したページから候補が1件も得られないとき、前の候補を置き換えずに止まることを確かめるテストを `data/tests/unit/test_lists.py` に書く（固定のページは `data/tests/fixtures/` に置く）
- [ ] T021 [P] [US1] 候補のまとめ（公式サイトの URL が施設の記録の URL と同じ候補が1施設にまとまること、URL を持たない候補と、URL が施設の記録のどれとも同じでない候補が公式サイトのない候補になること、まとまった候補がない施設で止まること）、使えない出典を除くこと（候補の値を加えてから除き、候補 ID の順で代表の名前を繰り上げ、URL が公式サイトの範囲にある出典は規約が `使える` ときだけ使い、名前か記録の廃業が残らない施設と、出典の規約の確認がない出典で止まる。公式サイトの規約が `使えない` 施設は、名前・種別・廃業が残らなくても止まらず、関東の施設なら「公式サイトが規約で使えない」になる）、種別（施設の記録の種別を使い、使えない出典を除くと種別が残らない施設で止まること）、関東の判定（除いたあとの都県のどれかが関東の1都6県。都県が残らない施設は関東の施設でない）、収録しない理由の順（規約が `使えない` か公式サイトの URL が `見送り（robots.txt）` → 廃業。公式サイトの URL が `失敗` か `対象外` の施設は収録する）、公式サイトのない候補の数え方（関東の候補を、正規化した名前が同じものごとに1件とし、「公式サイトがない」にする）、見つけた施設の数（関東の施設の数と公式サイトのない候補の件数の和。関東の外は数えない）を、空の入力・関東の外の施設・URL が同じ複数の候補・名前の表記の幅だけが違う公式サイトのない候補・廃業の施設・種別の出典が使えない施設を含む固定の入力と期待する件数で確かめるテストを `data/tests/unit/test_inclusion.py` に書く
- [ ] T022 [P] [US1] 分母・収録数・漏れた施設の数え方（分母が `対象` の比較 ID の数で、`対象外` を数えないこと、施設 ID のない `対象` の比較 ID が漏れた施設に入ること、施設 ID があってもデータセットに載っていなければ漏れた施設に入ること、分母が0なら `coverage` が `null`）と、比較の一覧の行の出典に確認がなければ止まることを確かめるテストを `data/tests/unit/test_evaluation.py` に書く
- [ ] T023 [P] [US1] 固定の記録と `MockTransport` と差し替えた LLM で `import-list`・`build`・`evaluate` を実行し、US1 の受け入れシナリオ 1〜8（5. は管理する自治体の施設だけのページを公式サイトとし、規約が `使える` 場合）、環境省の一覧表の候補に人が公式サイトの URL を書き加えると、同じ URL の都県・市町村の一覧の候補と1施設になること（SC-004）、一覧のリンク先が公式サイトでない候補は、人が URL を書き換えれば施設にまとまり、書き換えなければ「公式サイトがない」になること、公式サイトのない候補が `id` が `null` で `candidate_ids` を持って `excluded.json` に載ること、種別が施設の記録の値になり、山域・位置が候補 ID の順で最初の候補の値1つになること、施設の値の `url` がどれも施設の `sources` にあり、`sources` が候補の出典の URL と取得した日時を、同じ URL は1件にまとめて最新の取得の日時で持つこと（候補の出典と施設の記録の種別の出典が同じ URL で違う日時の施設を含む。SC-002、FR-007）、同じ一覧を取り込み直すと、施設の `sources` のその一覧の URL が新しい取得の日時の1件になり、環境省の一覧表を取り込み直しても、人が公式サイトの URL を書き加えた前の候補と名前が同じ新しい候補が、その URL を引き継いで同じ施設にまとまること、robots.txt が公式サイトの URL を許さない施設が「公式サイトが規約で使えない」で `excluded.json` に載ること、robots.txt が届かない施設が除外されずに `dataset.json` に載り、バッチが止まらないこと、`batch_started_at` がバッチを始めた日時であること、出力の `dataset.json`・`excluded.json`・`evaluation.json` が出力の型（`models.py`）で読み直せることと、`dataset.json` が T027 の US1 の項目だけを持ち、FR-005 の項目と `closed_url` を持たないことを確かめるテストを `data/tests/integration/test_us1_list.py` に書く

### Implementation for User Story 1

- [ ] T024 [US1] T025 と T026 の前に、架空の固定の本文（公式サイトを模したページと、一覧を模したページ。実データを写さない）を、T019 の窓口で既定のモデルに、構造解析の JSON Schema（公式サイトは FR-005 の項目・休業の情報・位置、一覧は候補の値）とともに送り、応答が JSON Schema に従って pydantic の検証を通るかと、引用が本文からそのまま写した日本語になっていて「引用の照合」を通るかを確かめる（research.md の4.）。従わないか引用の質が足りなければ T025 に進まず、spec の未決事項に書いて人に確認する
- [ ] T025 [US1] T026 の前に、出典の規約の確認が `使える` 実データの環境省の一覧表を取得し、伏せた本文の PDF の1ページを、T019 の窓口で候補の値（名前・都県・山域・位置・公式サイトの URL）の JSON Schema とともに LLM に送り、1ページの施設の値が1回の応答に収まるかを確かめる（research.md の1.）。実データと応答はコミットしない。収まらなければ T026 に進まず、spec の未決事項に書いて人に確認する
- [ ] T026 [P] [US1] 一覧の URL を fetcher で取得し、本文を取り出して伏せ、候補の JSON Schema で、HTML なら1回、PDF ならそのページごとに LLM に送り、引用の照合を通った値で施設ごとの候補を作り（位置は10進の度に直す）、同じ URL で同じハッシュのページを取り込まず、ハッシュが違えばその URL の候補を置き換えて候補 ID と人が書き加えた公式サイトの URL を引き継ぐ処理を `data/src/yamagoya_data/lists.py` に作る（contracts/cli.md の `import-list`、data-model.md の「候補」、候補.公式サイトの URL、候補.山域、候補.位置、候補.取り込んだページ、候補.候補 ID、「引用の照合」）
- [ ] T027 [P] [US1] 比較の一覧の行（data-model.md の 比較の一覧.名前、比較の一覧.都県、比較の一覧.出典、比較の一覧.比較 ID）と比較 ID ごとの判断（data-model.md の 比較の一覧.対象か、比較の一覧.施設 ID）と、出力の `dataset.json`・`excluded.json`・`evaluation.json` の型を `data/src/yamagoya_data/models.py` に加える（contracts/dataset.md）。`dataset.json` の型は US1 の項目（`schema_version`、`batch_started_at`、施設の `id`、`sources`、`names`、`type`、`prefectures`、`mountain_area`、`position`）だけにし、FR-005 の項目と `closed_url` は US2 で加えるまで型にも JSON Schema にも含めない（空の配列は `取れなかった` を、`null` は休業でないことを意味するので、それで代わりにしない）。`excluded.json` と `evaluation.json` は contracts/dataset.md の形のとおりにする
- [ ] T028 [US1] `import-list --url <URL> [--model <モデル>] [--rpm <回数>]` を `data/src/yamagoya_data/cli.py` に加え、サブコマンドと `CLOUDFLARE_ACCOUNT_ID`・`CLOUDFLARE_API_TOKEN` を `AGENTS.md` に加える（contracts/cli.md）
- [ ] T029 [US1] 候補のまとめ、使えない出典の除去（施設の記録の種別を含む）、関東の判定、収録しない理由、公式サイトのない候補の数え方、見つけた施設の数を `data/src/yamagoya_data/inclusion.py` に作る（data-model.md の「収録するか」、施設.種別、施設.公式サイト、施設.規約の確認、施設.廃業、候補.公式サイトの URL、出典の規約の確認、spec.md の FR-001a、FR-001c）
- [ ] T030 [US1] バッチの始まりと、規約が `使える` 関東の施設の公式サイトの URL の robots.txt の確認をホストごとの並行で行うこと（許さなければ `見送り（robots.txt）`、届かなければ `失敗` の取得の記録を残し、バッチは止めない）、施設にまとまった候補の名前・都県・山域・位置を加え、山域・位置を1つに決め、種別を施設の記録から加え（data-model.md の「値の決め方」）、施設の出典の一覧を作ること、収録する施設を `dataset.json` に、収録しなかった施設を `excluded.json` に書き出す処理を `data/src/yamagoya_data/build.py` に作る（data-model.md の「バッチ」、「収録するか」）
- [ ] T031 [US1] `build [--output-dir <DIR>]` を `data/src/yamagoya_data/cli.py` に加え、`build` を `AGENTS.md` に加える（contracts/cli.md）
- [ ] T032 [US1] 分母・収録数・収録率・漏れた施設の計算を `data/src/yamagoya_data/evaluation.py` に作り、`evaluate [--dataset-dir <DIR>] [--output <PATH>]` を `data/src/yamagoya_data/cli.py` に加えて `AGENTS.md` にも加える（分母は `対象` の比較 ID の数。比較の一覧の行の出典に確認がなければ止まる。contracts/dataset.md の `evaluation.json`、data-model.md の 比較の一覧.対象か）
- [ ] T033 [US1] `schema [--output-dir <DIR>]` を `data/src/yamagoya_data/cli.py` に加え、生成した JSON Schema を `data/schema/` にコミットし、`schema` と JSON Schema の差分の確かめ方（quickstart.md の1.）を `AGENTS.md` に加える（contracts/cli.md）

**Checkpoint**: US1 だけで、関東の山小屋の一覧と収録しなかった施設の記録、収録率が出る

---

## Phase 4: User Story 2 - 泊まる候補の小屋の営業と予約の情報を見る (Priority: P2)

**Goal**: 1回のバッチで、公式サイトをホストごとに並行してたどって取得し、施設ごとに全ページを伏せてまとめて Workers AI で構造解析して、引用で裏づけた FR-005 の項目の値と休業のページと位置をデータセットに加え、営業期間に指定した日の営業を条件の組み合わせで判定できる構造を持たせる。公式サイトの URL の取得が失敗か対象外の施設も、詳しい情報を取れなかったとして収録する

**Independent Test**: 固定の HTTP の応答と差し替えた LLM の応答で `build` し、各項目の値が、引用がそのページの本文にあり期待する値のとおりであること、値のページが施設の `sources` に取得の日時で入ること、`取れなかった` 項目が空の配列になること、営業期間の構造が出力に出ること、公式サイトに書かれた休業が `closed_url` になること、取得が失敗した施設がバッチを止めずに収録されることを確かめる（spec.md の US2 の受け入れシナリオ 1〜7）

### Tests for User Story 2

- [ ] T034 [P] [US2] `MockTransport` で、公式サイトの URL から幅優先でリンクをたどり、公式サイトの範囲の URL だけを取得すること、ページでない拡張子（画像など）のリンクと、クエリ（`?`）付きの URL と、`.cgi` の URL をたどらないこと、フラグメントを除いて同じ URL と、スキームだけが違う URL（`http://` と `https://`）を二度取得しないこと、転送の結果すでに取得した URL（スキームだけが違うものを含む）に着いた取得を `対象外` にすること、別のページが `失敗` でもほかのページの取得を続けること、`成功` が30件で取得を終えることを確かめるテストを `data/tests/unit/test_crawl.py` に書く
- [ ] T035 [P] [US2] 固定の HTTP の応答と差し替えた LLM で `build` し、施設ごとに取得してから LLM に1回だけ送ること、LLM に送る本文の電話番号とメールアドレスが伏せてあること、ホストが違う施設を同時に8ホストまで取得し、同じホストの施設を順に取得すること、並行した施設の LLM への要求が `--rpm` の間隔で送られること（差し替えた時計で）、公式サイトの URL の取得が `失敗`（robots.txt が届かない場合を含む）か `対象外` の施設を送らずに `見送り` の記録を残し、バッチを続けること、構造解析が失敗した施設（形に合わない、5xx か届かない、文脈を超える）に `失敗` の記録を残し、バッチを続けること、API の上限で止まったあと `build --resume` で同じバッチを続け、構造解析の記録がある施設（`失敗` を含む）を飛ばし、止まった施設を取得からやり直すこと、再開するバッチがなければ止まること、新しいバッチが前のバッチの記録を使わないこと（FR-013）を確かめるテストを `data/tests/integration/test_us2_batch.py` に書く
- [ ] T036 [P] [US2] 固定の HTTP の応答と差し替えた LLM の応答で `build` し、US2 の受け入れシナリオ 1〜7（営業期間・宿泊・公式サイト・予約のリンクが出ること、`取れなかった` 項目が空になること、休業、取得が失敗か対象外の施設が収録され、公式サイト以外の FR-005 の項目が空で `closed_url` が `null` になり、山域と位置が候補の値になること）、構造解析が `失敗` の施設が収録され、公式サイト以外の FR-005 の項目が空で `closed_url` が `null` になり、位置が候補の値になり、`official_site` の出典が公式サイトの URL の取得の日時になること（FR-013）、構造解析の値が `quote` と `url` を持ち、整形した文を持たないこと、構造解析の値の `url` がそのバッチの取得の記録の最後に本文を返した URL で、`sources` にその URL がその取得の日時で入ること（SC-002）、`official_site` が公式サイトの URL で、`sources` にその URL が、公式サイトの URL の取得が `成功` ならその取得の日時、`失敗` か `対象外` なら施設の記録の確かめた日時で入ること（FR-013）、これらの URL が候補や施設の記録の出典と同じ URL のときは、`sources` のその URL が1件で、日時がそのうち最新のものになること（一覧と公式サイトのページが同じ URL の施設を含む。FR-007）、`booking_urls` がページの `a` 要素の `href` にある http(s) の URL だけを持ち（`mailto:`・`tel:` を持たない）、見つけたページが `sources` に入ること、公式サイトの別のページの値もどれかを選ばずに残ること（FR-009）、営業期間の構造（期間の端の年、`year_round`、休業日、`condition_ranges`）が出力に出ること（通年の語がある値と、期間がなく定休日（曜日の休み）だけの値の `year_round` が `true` になり、和暦の年（元年を含む）が西暦で出ることを含む。SC-006、FR-010、FR-014）、休業の情報が年を持たないか年がバッチを始めた日時の年と同じなら `closed_url` が取得の順で最初に当たったページになり、年が違えば `null` になること、構造解析の位置（10進と度分秒）があれば取得の順で最初のものが候補の値より優先され、10進の度に直されること、公式サイトに山域が書かれていても `mountain_area` が候補の山域（なければ `null`）になること（FR-002b）、出力が出力の型（`models.py`）で読み直せることを確かめるテストを `data/tests/integration/test_us2_build.py` に書く

### Implementation for User Story 2

- [ ] T037 [P] [US2] 構造解析の記録（data-model.md の 構造解析の記録.施設 ID、構造解析の記録.解析したか、構造解析の記録.引用、構造解析の記録.ページ、構造解析の記録.休業する年、構造解析の記録.予約のリンクの URL、構造解析の記録.緯度・経度、構造解析の記録.泊まれるか、構造解析の記録.営業期間の構造、構造解析の記録の項目の休業の情報と位置）の型と、出力の `dataset.json` の施設に加える FR-005 の項目（`business_periods`、`lodging`、`official_site`、`booking_urls`。`condition_ranges` と `closed_days` の形は contracts/dataset.md）と `closed_url` の型を `data/src/yamagoya_data/models.py` に加える
- [ ] T038 [P] [US2] 公式サイトの範囲のリンクのたどり（幅優先、フラグメントの除去、ページでない拡張子・クエリ付き・`.cgi` のリンクの除外、すでに取得した URL（スキームだけが違うものを含む）の除外、別のページの `失敗` での継続、`成功` 30件まで）を、HTML の `a` 要素を selectolax で読んで `data/src/yamagoya_data/fetcher.py` に加える（data-model.md の「取得の記録」）
- [ ] T039 [US2] 公式サイトの構造解析を `data/src/yamagoya_data/extraction.py` に加える: 全ページの本文を、電話番号とメールアドレスを伏せてページの URL 付きで、FR-005 の項目・休業の情報・位置の JSON Schema（山域を含めない）で、休業の情報を施設が長く営業しないことを書いた文（年が書かれた文か「休業中」と明示した文）に限り、定休日・悪天候による休み・臨時の休みを含めないよう、和暦の元年は数を1として返すよう指示して、LLM に1回送る（data-model.md の「構造解析の記録」）
- [ ] T040 [US2] バッチで、ホストごとの並行で施設ごとに公式サイトの範囲を取得してから構造解析し、取得の記録と構造解析の記録をバッチごとに書き、公式サイトの URL の取得が `失敗` か `対象外` の施設は `見送り` の記録を、構造解析が失敗した施設は `失敗` の記録を残して続け、`--resume` で最後のバッチを続ける処理と、構造解析の値から FR-005 の項目（公式サイトの項目の出典は FR-013 の例外を含む）と休業のページと位置（公式サイトを優先し、10進の度に直す）を作り、施設の出典の一覧に加えて `dataset.json` に書き出す処理を `data/src/yamagoya_data/build.py` に加える（data-model.md の「バッチ」、「休業の状態」、「値の決め方」）
- [ ] T041 [US2] `build` に `--resume`・`--model <モデル>`・`--rpm <回数>` を加え、`CLOUDFLARE_ACCOUNT_ID` と `CLOUDFLARE_API_TOKEN` を記録にも出力にも標準エラーにも書かない処理を `data/src/yamagoya_data/cli.py` に加え、`--resume`・`--model`・`--rpm` を `AGENTS.md` に加える（contracts/cli.md）
- [ ] T042 [US2] `schema` で `data/schema/` の JSON Schema を作り直してコミットする

**Checkpoint**: US1 と US2 で、施設ごとに営業の判断に要る値が出典の意味のまま分かる

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: 文書と検証の仕上げ

- [ ] T043 [P] Install と Usage に、`data/` のセットアップと quickstart.md のコマンドを `README.md` に書く（Standard Readme の節だけを使う）
- [ ] T044 quickstart.md の1.を実行し、すべて成功し `data/schema/` に差分がないことを確かめる
- [ ] T045 quickstart.md の2.を、出典の規約の確認と、公式サイトの URL を持たない候補への URL の書き加えと、リンク先が公式サイトでない候補の URL の書き換えと、公式サイトごとの施設の記録（規約の確認、種別を含む）を人が記録してから、実データで手で行い、期待する結果（SC-001 の収録率90%以上、SC-002、SC-003 の30件の照合、SC-004、SC-005 の位置を持つ施設の数と割合、SC-007）を確かめる。公式サイトのない候補を正規化した名前で1件と数えたときのずれ（同じ名前の別の施設、表記の違う同じ施設）を測り、ずれが大きければ spec の未決事項に書いて人に確認する。実データと出力はコミットしない（`specs/001-kanto-mountain-hut-dataset/quickstart.md`）

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 依存なし
- **Foundational (Phase 2)**: Setup のあと。すべてのユーザー機能を止める
- **User Stories (Phase 3+)**: Foundational のあと。下のユーザー機能の依存のとおり、優先度の順（P1 → P2）に進める
- **Polish (Phase 5)**: 進めるユーザー機能が終わったあと

### User Story Dependencies

- **User Story 1 (P1)**: Foundational のあと。ほかのユーザー機能に依存しない
- **User Story 2 (P2)**: `build.py` と `dataset.json` の型は US1 で作るので、US1 のあと

### Within Each User Story

- テストを先に書き、失敗することを確かめてから実装する
- 型（`models.py`）→ 処理 → サブコマンド（`cli.py`）の順
- `cli.py`・`models.py`・`build.py`・`extraction.py`・`fetcher.py` を触るタスクは同じファイルなので、並行しない

### Parallel Opportunities

- Setup の T004〜T006
- Foundational の同じ PR の中の、別のファイルのテストと実装（PR の分け方は Implementation Strategy）
- 各ユーザー機能のテスト（[P] の付いたもの）
- US1 の T026 と T027（T024 と T025 の確認のあと）、US2 の T037 と T038

---

## Parallel Example: User Story 1

```bash
# US1 のテストをまとめて書く
Task: "data/tests/unit/test_lists.py"
Task: "data/tests/unit/test_inclusion.py"
Task: "data/tests/unit/test_evaluation.py"
Task: "data/tests/integration/test_us1_list.py"

# 別のファイルの実装を並行する
Task: "data/src/yamagoya_data/lists.py"
Task: "data/src/yamagoya_data/models.py の比較の一覧と出力の型"
```

## Parallel Example: User Story 2

```bash
Task: "data/tests/unit/test_crawl.py"
Task: "data/tests/integration/test_us2_batch.py"
Task: "data/tests/integration/test_us2_build.py"

# 別のファイルの実装を並行する
Task: "data/src/yamagoya_data/models.py の構造解析の記録と FR-005 の項目の型"
Task: "data/src/yamagoya_data/fetcher.py のリンクのたどり"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Phase 1（Setup）と Phase 2（Foundational）を終える
2. Phase 3（US1）を終える
3. 固定の入力のテストで US1 を確かめる

### Incremental Delivery

AGENTS.md のとおり、実装の PR はユーザー機能ごとに分ける。

1. Setup と Foundational の PR（共通の基盤）。400行を目安に収めるため、次の6つの PR に分け、この順に、前の PR がマージされてから次の PR を作る
   1. 開発環境の用意（T001〜T006）
   2. 設定と記録の読み書き（T007、T008、T013、T015、T016 と、T014 のうち照合する値を除く型）
   3. サイトの取得（T009、T017）
   4. LLM に送る本文の用意（T010 と、T011 のうち HTML の本文と相対リンクの取り出しのテストと、T018 のうち本文の取り出しと電話番号とメールアドレスの伏せ。selectolax と pypdf はこの PR で加える）
   5. 値を出典で確かめる（T011 の残りと、T014 の照合する値の型と、T018 の残りの引用・数・通年・リンクの照合と度・分・秒と和暦の年の変換）
   6. Workers AI の窓口（T012、T019）

   各 PR では、その PR で作る部分のテストを先に書き、失敗することを確かめてから実装する。2つの PR に分けた T011、T014、T018 は、残りを入れる PR で `[x]` にする。
2. US1 の PR（MVP）
3. US2 の PR（Polish を含める）

出力の最終の形は contracts/dataset.md とする。ユーザー機能の PR ごとに、そのユーザー機能で出す項目をその形のとおりに出し、まだ出さない項目は出力にも JSON Schema にも含めない。`dataset.json` は US1 で施設の基本の項目と `sources` を、US2 で FR-005 の項目と `closed_url` を出す。`mountain_area` と `position` は US1 で一覧の候補の値を出し、US2 で `position` だけ公式サイトの構造解析の値を優先する（形は変えない）。`mountain_area` は US2 でも一覧の候補の値だけにする。`excluded.json` と `evaluation.json` は US1 で最終の形にする。

PR が400行を超える場合は、ユーザー機能をさらに小さな振る舞いに分けられないかを検討し、分けられなければ理由を PR の本文に書く。

### Parallel Team Strategy

ユーザー機能は US1 → US2 の順に依存するので、ユーザー機能ごとに担当を分けて並行には進めない。並行できるのは、上の Parallel Opportunities のタスクだけ。

---

## Notes

- [P] は、別のファイルで、未完了のタスクに依存しないもの
- [Story] は、タスクとユーザー機能の対応を示す
- 実データと API トークンはコミットしない（テストの固定の入力は手で作る）
- 新しいサブコマンドや構成を加える PR では、同じ PR で `AGENTS.md` も更新する
- 設計書にない振る舞いを見つけたら、実装を進めずに spec の未決事項に書いて人間に確認する
