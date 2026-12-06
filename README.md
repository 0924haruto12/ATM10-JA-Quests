# All The Mods 10 (ATM10 8.6) — クエストブック 日本語化パッチ

Minecraft 1.21.1 (NeoForge) の大型 Modpack **All The Mods 10 (ATM10 8.6)** における FTB Quests クエストブックを **全 71 ファイル・全 9,236 キー（100%）** 日本語化する非公式翻訳パッチです。

## ダウンロード

[Releases](https://github.com/0924haruto12/ATM10-JA-Quests/releases) ページから最新版の `ATM10-8.6-Quests-ja_jp-v1.0.0.zip` をダウンロードしてください。

## 収録範囲と変更内容

- **収録対象**: `config/ftbquests/quests/lang/ja_jp/` 配下の全 71 `.snbt` ファイル（全 9,236 キー / 100%）
- **補完内容**:
  - ATM10 公式同梱の既存日本語訳（6,889 キー）をベースに、未翻訳だった **13 チャプター丸ごと**（`Draconic Evolution`, `Neo Vitae`, `The Aether`, `Refined Storage`, `Create Addons`, `Deeper and Darker`, `Extended & Advanced AE`, `Modern Industrialization` [Steam / Electric / Digital / Endgame], `Apotheosis Gear`, `Auroral`）と、33 ファイルの不足分（計 **2,343 キー**）を補完しました。
  - 既存日本語訳の中で英語のまま残っていた説明文 **4 件**（`basic_armor.snbt` 3 件・`immersive_engineering.snbt` 1 件）も日本語化しています（計 **2,347 キー** を新規翻訳・更新）。
  - 既存日本語訳の `chapters/occultism.snbt` に含まれていた型不整合（`quest.6CCDEEDA2C99DA66.quest_desc` が文字列になっていた箇所をリスト形式へ修正）1 件を修正しています。
- **翻訳方式**: 新規補完部分は各 Mod 同梱の `ja_jp.json` 用語を参照しつつ AI 翻訳を活用して作成しました。誤訳・不自然な表現などがあれば Issue 等でお知らせください。

## `resourcepacks/` ではなく `config/` 形式である理由

Minecraft 1.21.1 以降の FTB Quests（Ver 2101.x）は、通常のリソースパック（`assets/*/lang/*.json`）ではなく、インスタンス内の `config/ftbquests/quests/lang/<locale>/` 配下の `.snbt` ファイルを直接読み込む仕様になっています。そのため、本パッチは `config/` フォルダへ上書き配置する形式で配布しています。

## 導入方法

### シングルプレイ / クライアント環境

1. `ATM10-8.6-Quests-ja_jp-v1.0.0.zip` を展開し、中の `config` フォルダを ATM10 インスタンスのルートフォルダ（`config/` や `mods/` がある階層）に上書きコピーします。
   - 配置例: `<ATM10インスタンス>/config/ftbquests/quests/lang/ja_jp/...`
2. Minecraft の言語設定を **日本語（日本）** に設定します。
3. ゲーム起動中に適用する場合はワールド内で `/ftbquests reload` を実行するか、クライアントを再起動してください。

> **Tip（英語 UI のままクエストだけ日本語で読みたい場合）**:
> Minecraft の言語設定を **English (US)** のまま（アイテム名を英語にして JEI 検索しやすくしつつ）、クエストブック画面内の FTB Quests クライアント設定（歯車アイコン → Language / Locale）から `ja_jp` を選択すると、クエスト本文だけを日本語表示できます。

### マルチプレイサーバー

1. サーバーのルートフォルダに ZIP 内の `config` フォルダを上書き展開します。
2. サーバーを再起動するか、サーバーコンソール／OP 権限で `/ftbquests reload` を実行します。
3. FTB Quests がサーバーから言語テーブルをクライアントへ自動同期するため、クライアント側の言語設定が日本語（または FTB Quests 側で `ja_jp` 指定）であれば、クライアントへの個別導入なしで日本語クエストが表示されます。

## クレジット・ライセンス / 免責事項

- クエスト原文および公式同梱の既存日本語訳の著作権・権利は **AllTheMods Team** および各コミュニティ翻訳貢献者に帰属します。
- All The Mods 10 のクエストデータは **All Rights Reserved** ライセンスとなっています。公開 Modpack 等への無断再配布は避け、個人利用および身内・プライベートサーバーでのプレイ用途としてご利用ください。
- 本パッチは非公式のファンメイド翻訳補完であり、AllTheMods 公式とは無関係です。
