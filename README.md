# yamagoya-map

全国の山小屋情報を集約・可視化するサービス。

## 状態

設計中。最初の機能（MVP）として、関東の山小屋のデータセットを JSON で出力する機能を設計している。Web アプリ・MCP・全国への拡大は、まだ設計していない（[#16](https://github.com/hrysdev/yamagoya-map/issues/16)）。

## 開発

- 開発の進め方と規約: [AGENTS.md](AGENTS.md)
- 開発原則: [.specify/memory/constitution.md](.specify/memory/constitution.md)
- 機能ごとの設計書: `specs/<番号>-<機能名>/`（最初の設計書は PR で作成中）

要件と設計は GitHub Spec Kit の手順で `specs/` に書き、それを根拠に実装する。

## ライセンス

コードは [Apache License 2.0](LICENSE)。取得した実データ（OpenStreetMap や公式サイトのデータ）はリポジトリに含めない。
