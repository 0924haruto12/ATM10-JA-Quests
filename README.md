# All The Mods 10 (ATM10 8.6) — クエストブック 日本語化パッチ

Minecraft 1.21.1 (NeoForge) の大型 Modpack **All The Mods 10 (ATM10 8.6)** における FTB Quests クエストブックを **全 71 ファイル・全 9,236 キー（100%）** 日本語化する非公式翻訳パッチです。

使い方は2通りあります。

| 方式 | 日本語になる範囲 | 必要なもの |
|---|---|---|
| **A. クエストブック全体**（v1.0.0〜） | クエストのタイトル・説明文すべて | `config/` 上書き用 ZIP |
| **B. 説明文だけ**（v1.1.0〜） | 説明文とサブタイトルのみ。UI・アイテム名・クエスト名は英語のまま。リソースパックで ON/OFF できる | リソースパック ＋ サーバー側に1回だけ実行するスクリプト |

## ダウンロード

[Releases](https://github.com/0924haruto12/ATM10-JA-Quests/releases) ページの最新版から、使う方式のファイルをダウンロードしてください。

- 方式 A: `ATM10-8.6-Quests-ja_jp-v1.1.0.zip`
- 方式 B: `ATM10-8.6-QuestDesc-ja_jp-ResourcePack.zip` と `make_server_hook.py`

## 収録範囲と変更内容

- **収録対象**: `config/ftbquests/quests/lang/ja_jp/` 配下の全 71 `.snbt` ファイル（全 9,236 キー / 100%）
- **補完内容**:
  - ATM10 公式同梱の既存日本語訳（6,889 キー）をベースに、未翻訳だった **13 チャプター丸ごと**（`Draconic Evolution`, `Neo Vitae`, `The Aether`, `Refined Storage`, `Create Addons`, `Deeper and Darker`, `Extended & Advanced AE`, `Modern Industrialization` [Steam / Electric / Digital / Endgame], `Apotheosis Gear`, `Auroral`）と、33 ファイルの不足分（計 **2,343 キー**）を補完しました。
  - 既存日本語訳の中で英語のまま残っていた説明文 **4 件**（`basic_armor.snbt` 3 件・`immersive_engineering.snbt` 1 件）も日本語化しています（計 **2,347 キー** を新規翻訳・更新）。
  - 既存日本語訳の `chapters/occultism.snbt` に含まれていた型不整合（`quest.6CCDEEDA2C99DA66.quest_desc` が文字列になっていた箇所をリスト形式へ修正）1 件を修正しています。
  - v1.1.0: 別のクエストの訳がずれて入っていた説明文や、抜けていた説明文など **12 件**（11 ファイル）を修正しました。
- **翻訳方式**: 新規補完部分は各 Mod 同梱の `ja_jp.json` 用語を参照しつつ AI 翻訳を活用して作成しました。誤訳・不自然な表現などがあれば Issue 等でお知らせください。

## 方式 A が `resourcepacks/` ではなく `config/` 形式である理由

Minecraft 1.21.1 以降の FTB Quests（Ver 2101.x）は、通常のリソースパック（`assets/*/lang/*.json`）ではなく、インスタンス内の `config/ftbquests/quests/lang/<locale>/` 配下の `.snbt` ファイルを直接読み込む仕様になっています。そのため、本パッチは `config/` フォルダへ上書き配置する形式で配布しています。

## 方式 A の導入方法（クエストブック全体）

### シングルプレイ / クライアント環境

1. `ATM10-8.6-Quests-ja_jp-v1.1.0.zip` を展開し、中の `config` フォルダを ATM10 インスタンスのルートフォルダ（`config/` や `mods/` がある階層）に上書きコピーします。
   - 配置例: `<ATM10インスタンス>/config/ftbquests/quests/lang/ja_jp/...`
2. Minecraft の言語設定を **日本語（日本）** に設定します。
3. ゲーム起動中に適用する場合はワールド内で `/ftbquests reload` を実行するか、クライアントを再起動してください。

> **Tip（英語 UI のままクエストだけ日本語で読みたい場合）**:
> Minecraft の言語設定を **English (US)** のまま（アイテム名を英語にして JEI 検索しやすくしつつ）、クエストブック画面内の FTB Quests クライアント設定（歯車アイコン → Language / Locale）から `ja_jp` を選択すると、クエスト本文だけを日本語表示できます。

### マルチプレイサーバー

1. サーバーのルートフォルダに ZIP 内の `config` フォルダを上書き展開します。
2. サーバーを再起動するか、サーバーコンソール／OP 権限で `/ftbquests reload` を実行します。
3. FTB Quests がサーバーから言語テーブルをクライアントへ自動同期するため、クライアント側の言語設定が日本語（または FTB Quests 側で `ja_jp` 指定）であれば、クライアントへの個別導入なしで日本語クエストが表示されます。

## 方式 B の導入方法（説明文だけ日本語）

### 仕組み

1.21.1 の FTB Quests は、リソースパックの言語ファイルをクエスト本文に使いません。そこでサーバー側の英語クエストファイルのうち、説明文とサブタイトルの行だけを次の形に書き換えます。

```json
{"translate": "atm10q.quest.<ID>.quest_desc.<行番号>", "fallback": "<元の英語>"}
```

- リソースパックを入れた人: `atm10q.*` の訳が見つかるので日本語で表示されます。
- 入れていない人・OFF にした人: `fallback` の英語がそのまま表示されます。

### サーバー管理者（初回に1回だけ）

1. Python 3.9 以上を用意します。
2. `make_server_hook.py` と `ATM10-8.6-QuestDesc-ja_jp-ResourcePack.zip` を同じフォルダに置きます。
3. サーバーの `config/ftbquests` をバックアップします。
4. 次を実行します。

   ```sh
   python make_server_hook.py <サーバーのルートフォルダ> --apply
   ```

   `--apply` を付けないと、カレントフォルダの `atm10-questdesc-hook/` に出力するだけで、サーバーは変更しません。
5. サーバーを再起動するか、`/ftbquests reload` を実行します。ATM10 同梱の FTB Quests Lang Splitter が、書き換えた行を `lang/en_us.snbt` に取り込みます。置き換え前の値は `lang/recovery/` に保存されます。

スクリプトはリソースパックに訳がある行だけを書き換えます（5,728 行）。ほかの行やクエスト名は変更しません。すでに書き換え済みのファイルを見つけた場合は、何も書き込まずに終了します。

### プレイヤー

1. `ATM10-8.6-QuestDesc-ja_jp-ResourcePack.zip` を `resourcepacks/` に入れます。
2. Minecraft の言語は English のまま、Options → Resource Packs でこのパックを有効にします。

### 注意

- 説明文の中で `&#RRGGBB` 形式の色を使っている語は、`fallback`（英語表示）では近い標準16色で表示されます。リソースパックを入れていない人には、元の色と少し違って見えます。
- 元に戻すときは、手順3のバックアップから `config/ftbquests` を復元してください。

### サーバー用ファイルを配らず、スクリプトにしている理由

書き換えたクエストファイルには、ATM10 の英語原文がそのまま含まれます。ATM10 のクエストは All Rights Reserved のため、書き換え済みのファイルは配布せず、各自のサーバーにある原文から同じものを作るスクリプトを公開しています。スクリプトに含まれるのは、変換規則とクエスト ID、色の対応表だけです。

## クレジット・ライセンス / 免責事項

- クエスト原文および公式同梱の既存日本語訳の著作権・権利は **AllTheMods Team** および各コミュニティ翻訳貢献者に帰属します。
- All The Mods 10 のクエストデータは **All Rights Reserved** ライセンスとなっています。公開 Modpack 等への無断再配布は避け、個人利用および身内・プライベートサーバーでのプレイ用途としてご利用ください。
- 本パッチは非公式のファンメイド翻訳補完であり、AllTheMods 公式とは無関係です。
