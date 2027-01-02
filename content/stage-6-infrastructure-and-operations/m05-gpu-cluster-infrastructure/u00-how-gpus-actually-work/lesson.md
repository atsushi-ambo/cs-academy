# How GPUs Actually Work: Parallelism, CUDA, Memory Hierarchy, and LLMs

GPUクラスタを運用したりAIワークロードの性能を読み解いたりする前に、まず「**そもそもGPUの中で何が起きているのか**」を直感でつかみましょう。本ユニットでは専門用語を丸暗記せず、写真加工・図書館の机・文字の生成という身近なイメージから、**並列処理・CUDA・メモリ階層・タイリング・FlashAttention・LLMの推論**までを一本の線でつなげます。

---

## 1. まずは身近な例から：写真の明るさ調整 vs Undo（CPU と GPU）

コンピュータには主に2種類の得意技があります。

- **Undo（取り消し）を5回連続で押す仕事 → CPU が得意**
  3回目のUndoは2回目の結果に依存し、2回目は1回目の結果に依存します。順番通りに状態をたどる必要があるため、少数精鋭の高速な頭脳（コア）で分岐や複雑なロジックをさばく **CPU** が圧倒的に向いています。
- **集合写真全体を明るくする仕事 → GPU が得意**
  数百万個のピクセルに対して「自分の明るさに +20 する」という**同じルール**を適用します。左上のピクセル `(10, 40)` は、右下のピクセル `(900, 120)` の計算が終わるのを待つ必要がありません。互いに独立した大量の計算を同時に進める **parallel processing（並列処理）** に特化したのが **GPU** です。

```text
  CPU (Few fast generalists)        GPU (Thousands of simple workers)
  +------------------------+        +--+--+--+--+--+--+--+--+--+--+
  |   Big Core   | Control |        |  |  |  |  |  |  |  |  |  |  |
  |   & Cache    | & Branch|        +--+--+--+--+--+--+--+--+--+--+
  +------------------------+        |  |  |  |  |  |  |  |  |  |  |
  Step 1 -> Step 2 -> Step 3        +--+--+--+--+--+--+--+--+--+--+
  (Best for sequential Undo)        All pixels brightened at once!
```

ポイントは「GPUの1コアはCPUの1コアより賢くも速くもない」ということです。GPUの速さは、**単純で同じ形の仕事を、圧倒的な人数で同時に終わらせる設計**から生まれます。

---

## 2. GPUの中身：Kernel・Thread・Block・Grid・SM・Warp

GPUに仕事を依頼するとき、私たちが書くのは「**1ピクセルを処理する関数**」だけです。この関数を **kernel（カーネル）** と呼びます。GPU上で巨大な `for` ループを書くのではなく、「このカーネルを数万〜数百万人の作業員に一斉に実行してほしい」と指示します。

### 論理的なチーム分け（ソフトウェア側の見取り図）

- **thread（スレッド）**：カーネルを1回分実行する最小の作業員（例：1ピクセル担当）。
- **thread block（スレッドブロック）**：互いに協力できるスレッドの班。後述する高速な共有メモリを一緒に使えます。
- **grid（グリッド）**：画像全体など、仕事全体を覆うスレッドブロックの集まり。

```text
  Grid (entire photo)
  +------------------+------------------+
  | Block (0, 0)     | Block (1, 0)     |
  |  [t00 t01 t02..] |  [t00 t01 t02..] |
  |  [t10 t11 t12..] |  [t10 t11 t12..] |
  +------------------+------------------+
  | Block (0, 1)     | Block (1, 1)     |
  |  [t00 t01 t02..] |  [t00 t01 t12..] |
  +------------------+------------------+

  Global coordinate for thread (tx, ty) in block (bx, by):
    x = bx * bdx + tx
    y = by * bdy + ty
    if 0 <= x < width and 0 <= y < height: ...  # bounds guard!
```

画像の幅がブロックサイズの整数倍とは限らないため、**端のブロックにはみ出しスレッド（padding thread）が生まれます**。だからこそカーネルの先頭で `0 <= x < width and 0 <= y < height` の境界チェック（bounds guard）を入れ、範囲外のスレッドは何もせず終了します。

### 物理的な実行単位（ハードウェア側の見取り図）

GPUチップの中には、**SM（Streaming Multiprocessor）** と呼ばれる計算クラスタがたくさん並んでいます。割り当てられた thread block は、どれか1つの SM 上で動きます。

さらに SM の中では、スレッドは1人ずつバラバラに動くのではなく、**32人1組の隊列（warp：ワープ）** として同じ命令で一斉に実行されます。

```text
  SM (Streaming Multiprocessor)
  +--------------------------------------------+
  |  Warp Scheduler                            |
  |   Warp 0 (32 threads)  [ waiting on VRAM ] |  <-- stalled!
  |   Warp 1 (32 threads)  [ READY -> RUN!   ] |  <-- switched in instantly
  |   Warp 2 (32 threads)  [ READY           ] |
  +--------------------------------------------+
  |  Execution Cores  |  Shared Memory  | Regs |
  +--------------------------------------------+
```

ここで登場するのが **latency hiding（レイテンシ隠蔽）** です。
Warp 0 が遠いメモリからデータを取ってくるのを待っているあいだ、SM はぼーっと待たず、すでにデータがそろっている Warp 1 へ**瞬時に切り替えて計算を続けます**。お湯が沸くのを待つ間に別の野菜を切る料理人のように、「大量のワープを待機させておくこと」がGPUを遊ばせないコツです。

また、ブロック内のスレッド数が32の倍数でないとき（例：50スレッド）、`ceil(50 / 32) = 2` ワープ（64レーン）が割り当てられるため、最後の14レーンは遊んでしまいます。これがブロックサイズを 64, 128, 256 のように 32 の倍数に揃える理由です。

---

## 3. メモリ階層：図書館の書庫・作業机・付箋

「計算コアがたくさんあっても、データが届かなければ意味がない」——実際のGPU処理で最大のボトルネックになりやすいのが **memory bandwidth（メモリ帯域）**、つまり単位時間あたりにメモリから計算ユニットへ運べるデータ量です。

GPUのメモリは**図書館での調べ物**にたとえると一発で理解できます。

| GPUメモリ | 図書館のたとえ | 容量の感覚 | 速度の感覚 | 共有範囲 |
| --- | --- | --- | --- | --- |
| **VRAM / Global memory** | 広い書庫の棚 | 大きい（数十GB） | 遅い（遠い） | GPUの全スレッド |
| **Shared memory** | 自分たちの作業机 | 小さい（SMあたり数十〜数百KB） | かなり速い | 同じ thread block 内 |
| **Register（レジスタ）** | 手元の付箋 | ごく小さい | 最速 | 各 thread 専用 |

```text
  [ Registers / Sticky notes ]   <-- fastest, private to 1 thread
               ^
               |
  [ Shared Memory / Study desk ] <-- fast, shared by 1 thread block
               ^
               |
  [ Global VRAM / Library stacks ] <-- huge, slow, visible to whole GPU
```

計算自体は一瞬でも、毎回書庫（VRAM）まで歩いて往復していると、待ち時間だらけで実効速度が出ません。いかに「書庫から机（Shared Memory）へ運ぶ回数を減らすか」が勝負になります。

---

## 4. 隣同士をぼかす処理と Tiling（タイリング）

写真の**ぼかし（box blur）**を考えてみましょう。たとえば半径 `radius = 1` のとき、1ピクセルをぼかすには自分自身と上下左右・斜めを含む `3 x 3 = 9` ピクセルを読んで平均を取ります。

- **素朴な実装（Naive）**：全スレッドが毎回 VRAM（書庫）へ行って 9 ピクセルずつ読みます。隣り合うピクセルは同じ画素を何度も重複して読み直すため、帯域をムダ遣いします。
- **タイリング実装（Tiling）**：thread block 全体が担当する四角形（タイル）と、その周囲に `radius` 分だけ広げた**のりしろ（halo）**を**一度だけ VRAM から shared memory の机に運びます**。あとはブロック内の全スレッドが机の上から高速に 9 ピクセルを読みます。

```text
  Image (width x height)
  +-----------------------------------+
  |                                   |
  |     +--- halo (r=1) ---+          |
  |     |  +------------+  |          |
  |     |  | Tile core  |  |  loaded  |
  |     |  | (tile_w x  |  |  ONCE to |
  |     |  |  tile_h)   |  |  shared  |
  |     |  +------------+  |  memory  |
  |     +------------------+          |
  +-----------------------------------+

  Edge tiles clamp the halo to [0, image_w) and [0, image_h):
    hx0 = max(0, x0 - radius),  hx1 = min(image_w, x1 + radius)
    hy0 = max(0, y0 - radius),  hy1 = min(image_h, y1 + radius)
```

本ユニットの演習 `estimate_tiled_blur_loads` で試すと、たとえば `16 x 16` 画像を `8 x 8` タイル（`radius = 1`）に分けるだけで、グローバル読み込み回数は `2304` 回から `324` 回へ——**7.11倍**も削減できることが確かめられます。

---

## 5. ぼかしからAIへ：CNN・Batch・CUDAコア vs Tensor Core

実は、現代のAIで起きている計算も、この「タイリングと並列処理」の延長線上にあります。

- **CNN（畳み込みニューラルネットワーク）**
  ぼかしフィルタを「エッジ検出」や「模様検出」などの重みに置き換えて画像の上を滑らせる処理です。入力画像を1枚ずつではなく **batch（バッチ）** として複数枚まとめて流すことで、GPUの全SMを埋め尽くして効率を上げます。
- **CUDA core vs Tensor Core**
  - **CUDA core**：1つずつスカラの足し算・掛け算を行う汎用コア。
  - **Tensor Core**：小さな**行列同士の積和演算**を1命令でまとめて叩き込む専用ユニット。
  Tensor Core は桁違いの計算スループットを持ちますが、だからこそ**データ供給（メモリ帯域）が追いつかないとすぐ計算機が空回り**します。

---

## 6. Attention と FlashAttention：VRAM往復をなくす発想

LLMの中核にある **Attention** では、長さ `N` の文章のすべてのトークン同士が互いの関連度を計算するため、理論上 `N x N` の巨大なスコア行列が生まれます。

```text
  Naive Attention:
    Q, K (VRAM) -> compute N x N -> WRITE N x N to VRAM
                -> READ N x N    -> softmax -> WRITE to VRAM
                -> READ again    -> multiply V -> output (VRAM)
    (Too many slow trips to the library stacks!)

  FlashAttention (tiled):
    Load small Q, K, V tiles -> SM Shared Memory / Registers
      -> compute partial scores + online softmax INSIDE the SM
      -> keep running output on chip; NEVER materialize full N x N in VRAM!
```

**FlashAttention** の本質は魔法ではなく、第4章のぼかしタイリングとまったく同じ **IO-awareness（メモリ往復を減らす設計）** です。小さなタイルごとに計算と正規化（online softmax）を高速なオンチップメモリ上で完結させ、巨大な中間行列を遅い VRAM へ書き戻さないことで、結果を厳密に同じまま保ちながら劇的に高速化・省メモリ化します。

---

## 7. なぜLLMは「読むのは一瞬、書くのは1文字ずつ」なのか（Prefill vs Decode）

チャットで長い資料を貼り付けても返答が始まるのは意外と速いのに、出力は1トークンずつパラパラと出てきます。この違いは **Prefill** と **Decode** の構造差から生まれます。

```text
  PREFILL (prompt tokens are ALL known in advance):
    [t1] [t2] [t3] [t4]   ---> processed in PARALLEL waves!
     |    |    |    |
     +----+----+----+---> build initial KV cache (4 entries)

  DECODE (each new token depends on the previous one):
    Step 1: read KV[1..4] -> predict [t5] -> append KV[5]
    Step 2: read KV[1..5] -> predict [t6] -> append KV[6]
    Step 3: read KV[1..6] -> predict [t7] -> append KV[7]
    (MUST run one token at a time; reads grow every step!)
```

- **Prefill（プリフィル）**：プロンプトの全トークンが最初から分かっているため、並列処理の波（`ceil(prompt_tokens / attention_parallel_width)`）で一気に計算できます。GPUの計算コアがフル稼働しやすいフェーズです。
- **Decode（デコード）**：次の1トークン（`t6`）を選ぶには、直前に出たトークン（`t5`）が確定している必要があります。そのため出力トークン数 `out` だけ**直列のステップ**が必須になり、各ステップでこれまで蓄積した **KV cache** を毎回読み返します。結果として Decode は計算力よりも **メモリ帯域** に縛られやすくなります。

本ユニットの `simulate_prefill_and_decode` は、まさにこの「**並列な Prefill**」と「**直列かつ KV 読み込みが膨らむ Decode**」を数式で体感するシミュレーターです。

---

## 8. 参考：`nvidia-smi` を最初に眺める視点

実機GPUのある環境では、まず `nvidia-smi` で以下の3点を見る習慣をつけると、これまでの話が一気につながります。

```text
  +---------------------------------------------------------------+
  | Memory-Usage:  18420MiB / 81559MiB   <-- VRAM (library size)  |
  | GPU-Util:      94 %                  <-- SM activity proxy    |
  | Power Draw:    310W / 700W           <-- compute intensity    |
  +---------------------------------------------------------------+
```

- **Memory-Usage（VRAM使用量）**：書庫の空き残量。重み・バッチ・KV cache がここに入ります。
- **GPU-Util（稼働率）**：SMが仕事をしている時間の割合。**低くても「CPU側データ待ち」や「メモリ帯域待ち」**が起きていることがあります。
- **Power Draw（消費電力）**：Tensor Core が本当にぎっしり計算していれば電力も上がります。VRAMは満杯なのに電力が低いときは、Decode のようなメモリ帯域律速を疑うヒントになります。

次の `handson.md` では、GPUが付いていない普通のPCでも動くPython実験を通して、スレッド割り当て・タイリング・KVキャッシュ読み込みの振る舞いを手で確かめましょう。
