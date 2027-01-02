# 取り込める教材とライセンス

2026-11-26に、各リポジトリのLICENSEファイルと公式ページで確認した。教材の作り方は [design.md](design.md) の12章。

## 区分

- **A. 取り込んで改変してよい**: 出典とライセンスを書けば、本文・問題・テストをこのアプリの教材に組み込める。
- **B. 個人の非商用なら改変してよい**: CC BY-NC-SA。このアプリは本人の私的利用なので取り込める。公開・配布するなら同じライセンスで出す必要がある。
- **C. 参照だけ**: リンクし、構成を参考にする。本文・問題はコピーしない。

| 教材 | 内容 | ライセンス（確認方法） | 区分 | 使い方 |
|---|---|---|---|---|
| Exercism Python track | Python の演習（テスト付き）、概念の解説 | MIT（GitHub `exercism/python`） | A | Stage 1〜2 の Code 課題の土台。テストの形式も近い |
| Exercism problem-specifications | 言語に依存しない問題文と正解データ（152問、2026-11-26時点）。`leap` の正解データからPythonのテストを自動生成し、合格することを確認済み | MIT（GitHub `exercism/problem-specifications`） | A | 正解データから Python・C の課題とテストを機械的に作れる |
| Kubernetes 公式ドキュメント | 概念・チュートリアル | CC BY 4.0（kubernetes.io のフッター、`kubernetes/website`） | A | Stage 6 のハンズオンの土台。出典を書けば改変可 |
| Python 公式ドキュメント | Tutorial、Library Reference | PSF License v2。ドキュメント内のコード例は Zero-Clause BSD との二重ライセンス（docs.python.org/3/license.html） | A（コード例）/ 参照（本文） | コード例は自由に使う。本文は参照が中心 |
| freeCodeCamp | Web・Python・データの課題 | リポジトリ全体は BSD-3-Clause（`LICENSE.md`）。以前はカリキュラムが CC BY-SA 4.0 だった | 要確認 | 取り込む前に、該当ディレクトリのライセンスを個別に確認する |
| MIT Missing Semester | シェル、Git、エディタ、デバッグ | CC BY-NC-SA 4.0（リポジトリの `license.md`） | B | Stage 0 のハンズオンの土台 |
| Think Python 3rd ed. | Python 入門の教科書（無料公開） | CC BY-NC-SA 4.0（greenteapress.com） | B | Stage 1 の解説の参考・下敷き |
| Composing Programs | SICP系のPython教科書 | CC BY-SA 3.0（GitHub のREADME） | A（同じライセンスの継承が必要） | Stage 1〜2 の発展 |
| CS50（x、P、SQL、AI など） | 講義・課題 | CC BY-NC-SA 4.0 | B | 講義動画へのリンク、課題の構成を参考にする |
| UC Berkeley CS 61A / 61C / 162 / 188 | 抽象化・計算機構造・OS・探索 AI のシラバスと公開教材 | 各コース規定（参照のみ） | C | カリキュラム範囲・概念順序・演習テーマの参考のみ。本文・問題・コード・テストは完全オリジナル |
| MIT 6.006 / 6.046 / 6.1810 / 6.5840（6.824） | アルゴリズム・OS・分散システム（MapReduce / Raft）のシラバス | CC BY-NC-SA 4.0（OCW 範囲） / コース規定 | C | カリキュラム範囲・概念順序・演習テーマの参考のみ。本文・問題・コード・テストは完全オリジナル |
| CMU 15-213 / 15-445 | 2の補数・エンディアン・DB ストレージ/Buffer Pool・WAL 復旧 | 各コース規定（参照のみ） | C | カリキュラム範囲・概念順序・演習テーマの参考のみ。本文・問題・コード・テストは完全オリジナル |
| Stanford CS144 / CS229 | 信頼性トランスポート・TCP 再組立・Naive Bayes・勾配降下法 | 各コース規定（参照のみ） | C | カリキュラム範囲・概念順序・演習テーマの参考のみ。本文・問題・コード・テストは完全オリジナル |
| Princeton COS 226 / Nand2Tetris | Fenwick 木 / Segment 木・NAND→ALU 論理設計 | 各コース規定（参照のみ） | C | カリキュラム範囲・概念順序・演習テーマの参考のみ。本文・問題・コード・テストは完全オリジナル |
| NVIDIA 公式ドキュメント（GPU Operator / Driver / CUDA / DCGM / Xid / NCCL / DGX / GDS） | GPU ノード構築・ドライバ互換性・集団通信・診断・障害コード・ストレージ | 公開公式ドキュメント（参照のみ） | C | 概念・切り分け順序・用語の参考のみ。本文・問題・コード・テストは完全オリジナル |
| Ansible / DMTF Redfish / iPXE / Slurm / Kueue 公式ドキュメント | ベアメタル展開・構成管理・冪等ロールアウト・HPC ジョブ管理 | 公開公式ドキュメント（参照のみ） | C | 概念・運用フロー・用語の参考のみ。本文・問題・コード・テストは完全オリジナル |
| MIT OpenCourseWare | 講義ノート・課題 | CC BY-NC-SA 4.0 | B | Stage 2・4・7 の深掘り |
| OSTEP | OS の教科書（章ごとに無料公開） | 無料で読めるが、改変・再配布のライセンスは明示されていない | C | Stage 4 の参照 |
| Recursion | CS の日本語コース（初級は無料） | 商用サービス | C | 構成の参考と受講の対応表。本人がログインした画面で初級の形式を確認した（2026-11-27、[reference-platforms.md](reference-platforms.md)） |
| Progate | 日本語のプログラミング入門・実務コース（新コース・スライド・演習 IDE） | 商用サービス | C | ダッシュボード・スライド確認モーダル・スライド検索・差分表示・最新コース構成の参考のみ。本文・問題・図はコピーしない（2027-01-01、[reference-platforms.md](reference-platforms.md)） |
| LeetCode / HackerRank | 問題、Explore カード、模擬面接 | 商用サービス | C | 問題番号とURLで「次の練習」にする |
| 手元の本（Shiori・Kindle） | 技術書 | 著作権あり | C | 読む範囲（章・ページ）を示す。本人が選んだページを根拠に、オリジナルの問題を作る |

## 取り込むときの決まり

- 取り込んだファイルには、出典・ライセンス・変更点を `unit.yaml` の `attribution` に書く。
- A・B の教材も、品質基準（design.md 12章）の検証を通してから `published` にする。
- B の教材を含むUnitは、公開・共有しない（本人のMacの中だけ）。
- C の教材の文章・問題・図はコピーしない。言い換えた要約も作らない。

## 効果の見込み

- Exercism の problem-specifications を使うと、Stage 1〜2 の Code 課題とテストの多くは「正解データから自動で作る → 解説だけ書く」で済む。
- Kubernetes 公式チュートリアルを改変して使えるので、Stage 6 のハンズオンを一から書かなくてよい。
- 一から書く必要が大きいのは、Predict（四択）、日本の実務に合わせた例、英語の難易度の調整、Boss。
