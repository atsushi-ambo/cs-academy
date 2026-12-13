# CS Academy

> A self-paced learning platform with two independent curricula:
> **CS Quest** (gamified university-level CS) and **FDE Academy** (Forward Deployed Engineer prep).

---

## 🎮 CS Quest — Gamified Computer Science

University-level CS reorganized as an RPG. Journey through 17 worlds from undergraduate fundamentals
to graduate specialization, collecting XP and defeating bosses.

| | |
|---|---|
| 日本語 | [CS Quest 〜コンピュータサイエンス冒険譚〜](cs-quest/README.md) |
| English | [CS Quest — An Adventure Tale of Computer Science](cs-quest/en/README.md) |

**Three continents:**
- 🏝️ First Continent (Worlds 1–8 + Final Boss): undergraduate core — coding interviews & CS fundamentals
- 🌄 Second Continent (Worlds 9–14): advanced undergraduate — OS, DB, compilers, theory, algorithms
- ☁️ The Heavens (GRAD 1–4): graduate level — distributed systems, security, ML, architecture

---

## 🛰️ FDE Academy — Forward Deployed Engineer Curriculum

A complete ~29-week curriculum for landing FDE roles at OpenAI, Anthropic, Google, and Palantir.
Covers production engineering, LLM apps (RAG/agents/MCP), evals, enterprise deployment, and interview prep.

| | |
|---|---|
| English | [FDE Academy](fde-curriculum/README.md) |
| 日本語 | [FDE Academy 日本語版](fde-curriculum/ja/README.md) |

---

## 🧪 Local learning app (`app/`・`web/`・`runner/`)

Python・アルゴリズム・Web/SQL・OS/コンパイラ/ネットワーク・設計・Linux/Docker/Kubernetes・DDIA/システムデザイン・本番 AI を短いステップと復習で学ぶ、macOS 向けのローカルアプリです。全 266 ユニット（Stage 0〜7 すべて）をブラウザで進められます。各ユニットの参照シート・ハンズオン・英単語は「教材を読む」から開けます。

### 起動

Python 3.13 を使うための uv と、起動済みの Docker Engine（Docker Desktop や OrbStack）が必要です。ランナーは Mac 内の Unix ソケットへ接続します。セットアップで uv が Python 3.13 の環境を選び、`uv.lock` の PyYAML をインストールします。
テストを実行する場合は Node.js 22 以上も用意します。

```sh
make setup
make runner-image
make run
```

ターミナルに `CS Academy is ready at http://127.0.0.1:4350` と出たら、その URL を開きます。初回起動時に `data/`（0700）と学習用 SQLite が作られます。終了はターミナルで Ctrl+C を押します。

### スマホからアクセス（Tailscale Serve + PWA）

Mac で動かしている CS Academy に、Tailscale 経由でスマホから安全に HTTPS アクセスできます（サーバー自体は `127.0.0.1:4350` のまま外部に公開しません）。

1. Mac 側で Tailscale Serve を設定します（初回のみ）：
   ```sh
   tailscale serve --bg http://127.0.0.1:4350
   ```
2. 自分の Tailscale ホスト名（例: `my-mac.tail1234.ts.net`）を許可して起動します：
   ```sh
   CS_ACADEMY_ALLOWED_HOSTS=my-mac.tail1234.ts.net make run
   ```
3. スマホのブラウザ（Tailscale 接続済み）で `https://my-mac.tail1234.ts.net/` を開き、「ホーム画面に追加」すると PWA として全画面で使えます。下部タブバーやコード入力補助バー（`Tab`, `:`, `()`, `[]` など）が自動で有効になります。

### 学習

- **Path** はカリキュラム順に Stage、Module、Unit と修了数・スキルの★（★0〜3）を表示します。教材のある前提ユニットを修了またはスキップすると、次のユニットが開きます。
- **Today** は最後に開いた未修了ユニットの進捗と、全ユニットの累計 XP、ランク（Intern〜Staff）、Daily quest、今日の復習数、ストリークを表示します。15分モードでは、今日の復習または学習のクエストを1つ表示します。
- **Play** の **Run** はコードに「標準入力」の内容を渡します。**Run tests** はサーバーが選んだテストで判定します。コード課題の失敗回数と合格 XP は Run tests で更新されます。ヒントを開くと合格時の XP が減り、模範解答は合格後か Run tests で3回失敗した後に開きます。**Terminal**（ハンズオン手順と確認チェック）や **Boss**（制限時間つき総合テスト：四択＋コード課題）も Play 画面で完了できます。
- **Review Arena** は FSRS-5 による出題日にカードを表示します。1日最大10問を5分の目安で進めます。間違えたカードはラウンド終盤にもう一度出ます。正解は Good、不正解は Again で記録し、Play でヒントを使った正解は一段階ずつ下げます。
- **Placement** は Path から開けます。for ループ、Collections（Lists / Tuples / Dictionaries / Sets / List comprehensions）、関数定義、例外処理、クラスとオブジェクト、スタックとキュー、二分探索、再帰の基礎の計12ユニットに、四択4問と専用のコード課題1問があります。四択3問以上とコード課題の合格でスキップを選べます。スキップしたユニットの未登録の四択は1日2枚ずつ復習に加わり、不正解になると Today にそのユニットが表示されます。
- **Explain** は英文を書き、画面の評価項目に沿って自己採点します。完了と英文は SQLite に保存されます。ヘッダー右上の `A-` / `A` / `A+` で文字サイズを変更できます。

Docker またはイメージが起動できない場合は、結果欄に理由が表示されます。Docker Engine が起動していることを確認し、イメージがない場合は `make runner-image` を実行します。起動失敗では、テスト失敗回数や XP は変わりません。コード実行は10秒で打ち切り、出力は stdout と stderr にそれぞれ16 KiBまで保持します。

### バックアップと復元

「バックアップ」画面で作成済みのバックアップを確認し、選んで復元できます。既存の学習データがある場合、復元前にその状態も別のバックアップとして保存します。

CLI でも同じ操作ができます。既定の保存先は `~/cs-academy-backups` です。変更する場合は、リポジトリ外に 0700 のディレクトリを用意し、`CS_ACADEMY_BACKUP_DIR` をサーバーと CLI に同じ値で指定します。

```sh
make backup
make restore BACKUP=20261127T190000-0123456789ab
```

1. `make backup` が表示した日付付きフォルダの名前を控えます。その中の `academy.sqlite3` が SQLite のオンラインバックアップです。
2. `BACKUP=` に復元するフォルダ名を指定します。別の Mac では、日付付きフォルダごとバックアップディレクトリへ移してから復元します。
3. `Restored ...` が出たら、Today と Review Arena を開き、学習進捗と復習数を確認します。

P0 の永続データは SQLite にあります。エディタの未提出の下書きはブラウザのタブ内に保存されます。

### 検証

`make test` と `make test-web` の実行前に、`node --version` で Node.js 22 以上を確認します。CI は Node.js 22 を使います。

| コマンド | 成功の目安 |
| --- | --- |
| `make lint` | Ruff と教材検証が成功する |
| `make test` | Web、教材、FSRS、XP、配置テスト、バックアップと復元、HTTP と Docker のテストが成功する |
| `make test-web` | Web のテストが成功する |
| `make test-docker` | Docker の起動、隔離、出力上限、全ユニットの予想・並べ替え・コード課題と TCP e2e が成功する |
| `make audit` | `uv.lock` から抽出した依存を pip-audit が検査する |

Docker に接続できない場合、通常のテストは Docker の項目をスキップします。Docker に接続できてイメージが見つからない場合は失敗します。TCP の待ち受けが制限される環境では、通常テストの TCP 項目がスキップされます。CI では Docker と TCP の確認が必須です。週次・手動の監査では Python 依存とランナーイメージを検査します。

---

## License

© 2025 Atsushi Ambo. Licensed under [MIT](./LICENSE).

CS Quest references learning resources from [Coding Interview University](https://github.com/jwasham/coding-interview-university)
by [John Washam](https://github.com/jwasham) (CC BY-SA 4.0).
