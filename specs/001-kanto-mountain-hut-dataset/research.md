# Research: 関東の山小屋データセット

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

## 1. 施設の見つけ方

- **Decision**: 環境省の「山小屋等MAP」の一覧表（PDF）は、関東の行をプログラムで読み取って候補にする。都県・市町村の一覧は、人が URL を渡し、プログラムが1ページを取得して、公式サイトと同じ構造解析（4.）で、名前・都県・種別・公式サイトの URL の候補を作る。照合も公式サイトと同じ規則で、名前・都県・種別が一覧のページの本文にあることを確かめ、公式サイトの URL は引用を含むリンクから決める（[data-model.md](data-model.md) の「引用の照合」）。同じ施設の候補は、人が1つにまとめる。
- **Rationale**: FR-007b の出典に当たり、環境省の一覧は関東全体を1つの資料で見られる。都県・市町村の一覧は形式がまちまちで規則では読み取れないが、公式サイトと同じ構造解析と照合を使えば、仕組みを増やさずに読み取れ、作り直すときに人が写し直さなくてよい。名前・都県・種別は一覧に書かれたまま持つので、値そのものが本文にあることを確かめれば足りる。候補を施設にまとめることと種別を決めることは、出典を見比べる判断なので人が行う（FR-001a、FR-003）。
- **Alternatives considered**:
  - 都県・市町村の一覧を人が写す: 一覧が変わるたびに人が写し直す手間が要る。
  - 一覧ごとに読み取りの規則を書く: 一覧の数だけ規則を持ち続けることになる。
  - 検索サービスや OpenStreetMap で探す: FR-007b の出典に当たらない。

## 2. 公式サイト・規約・位置

- **Decision**: 公式サイトの URL、規約の確認、種別、都県は、人が出典とともに記録する。公式サイトの規約は、公式サイトごとに1回確かめ、`使える`（取得・原文の保存・LLM への送信をすべて許す）か `使えない` の1つと、根拠と確かめた日時を記録する。公式サイト以外の出典は、サイトごとに規約・ライセンスの判断だけを、公式サイトと同じく `使える`（取得・原文の保存・LLM への送信をすべて許す）か `使えない` で記録する。位置は人が記録せず、公式サイトの構造解析（4.）で緯度・経度が書かれていれば取り、環境省の一覧表に緯度・経度があれば候補の位置にする（1.）。住所から緯度・経度は求めない。環境省の一覧表に緯度・経度の列があるかは、実装の最初に実データで確かめ、なければ位置は公式サイトだけから取る。robots.txt は、プログラムが取得するとき（公式サイト、環境省の一覧表、都県・市町村の一覧）に確かめ、人は記録しない。
- **Rationale**: 公式サイトかどうかと規約の読み取りは、機械では確実に判断できない（FR-001b、constitution III）。100施設前後なら人が確かめられる。規約は使い道ごとに分けて記録しても、どれかを許さない公式サイトは使わないので、1つの判断で足りる。robots.txt は機械が読める形なので、取得のたびにプログラムが確かめる方が確実である。位置を人が地図から写すと、作り直すたびに人の作業が要る。緯度・経度が書かれているときだけ取れば、構造解析の照合（数字が引用の中にある）で確かめられる。
- **Alternatives considered**:
  - 取得・保存・送信の可否を URL ごとに記録する: 記録と照合の規則が増えるのに、公式サイトの中で規約が分かれることはまずない。
  - 位置を人が地理院地図から写す: 作り直すたびに人の作業が要る。
  - 住所から緯度・経度を求める（ジオコーディング）: 変換した位置が出典に書かれた意味かを引用で確かめられず（constitution II）、変換するサービスの規約の確認も増える。民間の地図は FR-007b の出典に当たらない。

## 3. 公式サイトの取得とバッチ

- **Decision**: 公式サイトの URL から、同じホストで公式サイトの URL で始まるページへのリンクを幅優先でたどり、HTML と PDF のページを1施設あたり30ページまで取得する。同じホストへの要求は5秒以上空け、robots.txt が許さない URL は取得しない。データセットは1回のバッチで作り、施設ごとに取得と値の取り出しを行ってから出力する。出力には、そのバッチの取得と取り出しの結果だけを使う。Gemini API の無料枠の上限で止まったときは、同じバッチを続きから再開する。
- **Rationale**: 営業期間などは公式サイトのどのページにあるかが施設ごとに違い、人がページを記録すると、ページの移動に気づけない。公式サイトの下に範囲を限れば、規約の確認は公式サイトごとに1回で足りる。1回のバッチの結果だけを使えば、取得の履歴から使う取得を選ぶ規則と、それに伴う停止の条件が要らず、バッチを回した日がそのまま値の時点になる。無料枠は1日の要求の数に上限があるので、止まった施設から続けられるようにする。
- **Alternatives considered**:
  - 取得するページを人が記録する: ページの移動や追加のたびに人の作業が要る。
  - 取得の履歴を持ち、URL ごとに最新の取得を使う: 古い取得と新しい取得が混ざり、使う取得を選ぶ規則と停止の条件が増える。

## 4. 値の取り出し（構造解析）

- **Decision**: Gemini API の無料枠で、1施設の取得したページの本文をまとめて1回送り、JSON Schema を指定した structured output により、項目ごとに値、引用、引用があったページの URL を返させる。営業期間は、月日の範囲・年・条件・休業日の構造も返させる。照合は、引用がそのページの本文にあることと、年・月・日と緯度・経度の数字が引用の中にあることの2つだけにし、当たらない値を捨てる（[data-model.md](data-model.md) の「引用の照合」）。既定のモデルは、無料枠のある最新の Flash-Lite 系にし、引数で変えられるようにする。位置は、緯度・経度が書かれていれば、引用とともに返させる。都県・市町村の一覧も、1ページの本文を1回送り、施設ごとの名前・都県・種別・公式サイトのリンクを同じように返させる（1.）。
- **Rationale**: 利用者が、LLM と引用の照合、無料枠の LLM を選んだ。ページの形式がまちまちで、規則だけでは取り出せない。施設ごとにまとめて送れば、要求は1回のバッチで施設の数（150回ほど）に収まり、ページをまたいだ書き方も読める。2つの照合で、引用が本文にない値と、引用にない年月日を持つ値を捨てられる。値の意味が出典と同じかは、利用者が必ず公式サイトを見ることを前提に、SC-003 で人が確かめる（FR-006）。
- **Alternatives considered**:
  - ページごとに送る: 要求の数が数千になり、ページをまたいだ書き方を読めない。
  - 項目を表す語や決まった表記の一覧で照合する: 一覧を持ち続ける手間に見合わないと利用者が決めた（spec の Clarifications）。
  - 人が読んで記録する: 作り直す（FR-013）たびに数時間かかる。
  - Groq の無料枠: 1日 200,000 トークンが上限で、1日に数十ページしか処理できない。
  - 有料の LLM: 利用者が無料枠を選んだ。

## 5. LLM に送る本文の個人情報

- **Decision**: 送る前に、本文（公式サイトと都県・市町村の一覧）の電話番号とメールアドレスをプログラムで伏せる。個人の氏名は、公式サイトごとに1回、人が確かめて記録する。氏名が載っている公式サイトの本文は送らない。
- **Rationale**: Gemini API の無料枠は、送った内容を Google の製品の改善と人によるレビューに使い、個人情報を送らないよう求める（8.）。電話番号とメールアドレスは決まった形で見つけられるが、氏名は機械では見分けられない。施設の連絡先は持たない（spec の Clarifications）。
- **Alternatives considered**:
  - 伏せるだけで人が確かめない: 氏名が送られる恐れが残る。
  - 取得した本文ごとに人が確かめる: 取得のたびに人の作業が要り、バッチで作り直せない。

## 6. 言語とツール

- **Decision**: Python 3.15（mise）と uv。`uv init` が作るアプリの形（src レイアウト、`uv_build`、`[project.scripts]`）を土台にし、配布名を `yamagoya-data`、コマンドを `yamagoya_data.cli:app` にする。

  | 用途 | 依存 |
  |---|---|
  | 型・検証・JSON Schema | pydantic v2 |
  | CLI | Typer |
  | HTTP | httpx |
  | HTML の本文とリンク | selectolax |
  | PDF の本文 | pypdf |
  | 人が書く記録 | PyYAML |
  | 作業データの置き場所 | platformdirs |
  | LLM | google-genai |
  | lint・format、型検査、テスト（dev） | Ruff、ty、pytest |

- **Rationale**: 利用者はモダンな構成を求めた。今の uv は、テンプレートを使わずに `uv init` だけでこの形を作れる。3.15 は2026年10月に出た最新の安定版で、selectolax・PyYAML・pydantic-core に 3.15 向けの配布物がある。依存一式が 3.15 で動くことは、最初のセットアップで `uv sync` とテストを通して確かめる。uv・Ruff・ty は設定を `pyproject.toml` にまとめられる。Typer は型注釈から CLI を作り、selectolax は HTML5 の解析と CSS セレクタを持ち、ty は型検査を受け持つ。robots.txt は、3.15 の標準ライブラリ `urllib.robotparser` がワイルドカード（`*`・末尾の `$`）を扱えるので、httpx で取得した robots.txt を `RobotFileParser.parse()` に渡して判定する。転送は自動で追わず、httpx の `response.next_request` を送る前に、転送先が公式サイトの範囲にあり robots.txt が許すかを確かめる。テストでは、取得に使う httpx のクライアントに httpx 標準の `MockTransport` を渡して固定の応答を返す（constitution IV）。google-genai は内部で別の HTTP ライブラリ（httpx2）を使うので、Gemini は `llm.py` の窓口ごと差し替える。
- **Alternatives considered**:
  - Scrapy: robots.txt や取得の間隔を任せられるが、たどるのは1施設30ページまでを同じホストに順に取得するだけで、並行の取得や Scrapy のプロジェクトの構成は要らない。公式サイトの範囲で転送を追うかの判断と、続きからの再開の記録は、どのみち自分で書く（constitution I）。
  - Protego: 3.15 の標準ライブラリで足りる。
  - RESPX: httpx 標準の `MockTransport` で足りる。
  - テンプレート（cookiecutter-uv、cookiecutter-pypackage、Copier、Hatch など）: 公開用の CI やフックまで含み、この CLI に要る骨格より広い。cookiecutter-data-science は、分析用のディレクトリ（`data/raw`・`notebooks/` など）を前提にし、実データをリポジトリの外に置くこの構成に合わない。
  - uv workspace、`apps/`・`packages/` の構成、Nx・Turborepo・moon: Python のプロジェクトが1つなので要らない。
  - mypy、Click、Cyclopts、beautifulsoup4、lxml: 動くが、切り替える要件がない。
  - TypeScript: PDF などデータ処理のライブラリが少ない。

## 7. 出力と作業データ

- **Decision**: データセットは JSON だけで出し、JSON Schema を pydantic から生成してリポジトリに置く。記録・原文・出力はリポジトリの外（platformdirs の利用者のデータの置き場所）に置く。
- **Rationale**: FR-012 は JSON と JSON Schema を求める。データセットは最終的に RDB に入れるので、CSV などの形は持たない。AGENTS.md は実データのコミットを禁じる。
- **Alternatives considered**: CSV も出す: 人が読む形は要らないと利用者が決めた（spec の Clarifications）。

## 8. 取得先の規約

- **Decision**: 次の取得先は、ここに書いた条件と結果で使う。施設の公式サイトと都県・市町村の一覧は、サイトごとに人が記録する（[data-model.md](data-model.md)）。

  | 取得先 | 適用される条件 | 結果 |
  |---|---|---|
  | 環境省（山小屋等MAP の一覧表） | 公共データ利用規約（第1.0版） | 複製・保存できる。出典を記録する。 |
    | Gemini API の無料枠 | Gemini API Additional Terms of Service（Unpaid Services） | 送った内容は製品の改善と人によるレビューに使われ、個人情報を送らないよう求める。公開ページの本文だけを、5.のとおり個人情報を除いて送る。Google 検索のグラウンディングは使わない。 |

- **Rationale**: constitution III は、取得先ごとに適用される条件と確認した結果を記録し、plan から参照できるようにすることを求める。施設の公式サイトと都県・市町村の一覧は数が多くサイトごとに条件が違うので、記録に残す。

出典: [環境省 著作権・リンクについて](https://www.env.go.jp/mail.html)、[Gemini API Additional Terms of Service](https://aistudio.google.com/docs/terms)、[Gemini API rate limits](https://aistudio.google.com/docs/rate-limits)、[Groq rate limits](https://console.groq.com/docs/rate-limits)、[urllib.robotparser（3.15）](https://github.com/python/cpython/blob/3.15/Lib/urllib/robotparser.py)、[HTTPX の転送の扱い](https://www.python-httpx.org/compatibility/#determining-the-next-redirect-request)、[uv init](https://docs.astral.sh/uv/concepts/projects/init/)、[HTTPX transports](https://www.python-httpx.org/advanced/transports/)、[google-genai](https://pypi.org/project/google-genai/)、[Python 3.15 の日程（PEP 790）](https://peps.python.org/pep-0790/)
