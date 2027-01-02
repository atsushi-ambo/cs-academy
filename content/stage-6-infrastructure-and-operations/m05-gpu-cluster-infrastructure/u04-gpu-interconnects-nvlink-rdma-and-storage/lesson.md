# GPU Cluster Interconnects & Storage: NVLink, InfiniBand, RoCEv2, and Parallel FS

大規模な分散学習や推論クラスタでは、GPU 単体の演算性能（FLOPS）を上げても、通信とストレージが遅ければ計算コアが待機状態（stall）に陥ります。このユニットでは、ノード内の **NVLink / NVSwitch**、ノード間の **InfiniBand / RoCEv2 / RDMA**、**NCCL** の帯域指標、そして並列ファイルシステムと **GPUDirect Storage (GDS)** によるチェックポイント I/O を整理します。

## 1. スケールアップ（ノード内）とスケールアウト（ノード間）

GPU クラスタのネットワークは 2 階層で設計します。

```text
+---------------------------+        +---------------------------+
| Node 1                    |        | Node 2                    |
|  [GPU0]---[GPU1]          |        |  [GPU0]---[GPU1]          |
|    \   NVLink  /          |        |    \   NVLink  /          |
|     [NVSwitch]            |        |     [NVSwitch]            |
|    /   NVLink  \          |        |    /   NVLink  \          |
|  [GPU2]---[GPU3]          |        |  [GPU2]---[GPU3]          |
|      |        |           |        |      |        |           |
|   [NIC0]   [NIC1] <==== IB / RoCEv2 (RDMA) ===> [NIC0]  [NIC1] |
+---------------------------+        +---------------------------+
       Scale-up                               Scale-out
```

- **Scale-up（ノード内）**：**NVLink** と **NVSwitch** が GPU 同士を PCIe や Ethernet よりはるかに高帯域・低遅延で直接接続します。Tensor Parallelism のような頻繁な同期はこの層に収めます。
- **Scale-out（ノード間）**：**InfiniBand** または **RoCEv2**（RDMA over Converged Ethernet v2）でノード間を接続します。**RDMA**（Remote Direct Memory Access）により、CPU や OS カーネルの TCP スタックを通さずにメモリ間転送を行います。
- **GPUDirect RDMA**：さらにホスト RAM へのコピーを省き、GPU メモリと NIC 間で直接データを行き来させます。

## 2. NCCL の集団通信と `algbw` vs `busbw`

分散学習では、全 GPU の勾配を集計して全 GPU へ返す **AllReduce** などの集団通信（collective operations）を **NCCL** が実行します。ベンチマークツール `nccl-tests`（`all_reduce_perf`）は 2 種類の帯域を出力します。

1. **`algbw`（Algorithm Bandwidth）**：単純にメッセージサイズを所要時間で割った値です（10 進の GB/s）。

$$\text{algbw} = \frac{\text{bytes\_count} / 10^9}{\text{elapsed\_sec}}$$

2. **`busbw`（Bus Bandwidth）**：Ring AllReduce のデータ転送量で正規化した値です。各 rank は Reduce-Scatter と AllGather の 2 フェーズで合計 $2 \times \frac{n-1}{n}$ 倍のデータを送受信するため、次式で換算します。

$$\text{busbw} = \text{algbw} \times \frac{2(n - 1)}{n} \quad (n = 1 \text{ のときは } 0.0)$$

| `num_ranks` ($n$) | 換算係数 $2(n-1)/n$ | `algbw = 100 GB/s` 時の `busbw` |
| ---: | ---: | ---: |
| 1 | `0.0` | `0.0 GB/s` |
| 2 | `1.0` | `100.0 GB/s` |
| 4 | `1.5` | `150.0 GB/s` |
| 8 | `1.75` | `175.0 GB/s` |
| 64 | `1.96875` | `196.875 GB/s` |

`algbw` はランク数で値が変わりますが、`busbw` に換算することで **異なるノード数の実験でもハードウェア理論ピーク値と直接比較** できます。

## 3. RoCEv2 のロスレス設計とネットワーク障害の切り分け

Ethernet 上で RDMA を動かす **RoCEv2** は、パケットロスに非常に弱いため **ロスレス Ethernet** を維持します。

- **ECN（Explicit Congestion Notification）**：スイッチが輻輳の兆候をパケットに印字し、送信側が早めに送信レートを落とします。
- **PFC（Priority Flow Control）**：キューが溢れる直前に上流へ一時停止フレームを送り、パケット破棄を防ぎます。ただし PFC が過剰に連鎖すると **PFC Storm（ヘッドオブラインブロッキング）** を引き起こし、クラスタ全体の速度が急落します。

### 切り分けカスケード（物理層 → 輻輳 → トポロジ）

遅い `nccl-tests` 結果を見たときは、必ず下の層から順番に切り分けます。

```text
Network Metrics
   |
   |  1. not link_up ?
   +--> "LinkDown"
   |
   |  2. fec_uncorrectable > 0 OR ber_high ?
   +--> "OpticsOrCableDegradation"
   |
   |  3. pfc_pause_pct >= 5.0 ?
   +--> "CongestionOrPFCStorm"
   |
   |  4. busbw_ratio < 0.8 ?
   +--> "TopologyOrRoutingBottleneck"
   |
   v
"Healthy"
```

たとえば光トランシーバ劣化（`fec_uncorrectable > 0`）があると再送や PFC が誘発され、`busbw_ratio` も低下します。先に物理エラーを見ずにトポロジやルーティングを疑うと、原因の取り違えが起きます。

## 4. 並列ファイルシステム・GPUDirect Storage・チェックポイント I/O

数千 GPU の長時間学習では、障害復旧に備えて定期的にモデル重みとオプティマイザ状態を **チェックポイント** として保存します。

```text
[Traditional I/O path]
  Storage (NVMe / Lustre) --> CPU RAM (bounce buffer) --> GPU VRAM

[GPUDirect Storage (GDS) path]
  Storage (NVMe / Lustre) ------------ DMA -------------> GPU VRAM
```

- **並列ファイルシステム（Parallel Filesystem）**：Lustre などのようにメタデータサーバ（MDT）と多数のオブジェクトストレージ（OST）を分離し、複数ノードから並列にストライプ読み書きします。
- **GPUDirect Storage (GDS)**：CPU メモリのバウンスバッファを介さずにストレージと GPU メモリを直接つなぎ、レイテンシと CPU 負荷を下げます。

### チェックポイント書き込み時間の見積もりモデル

- 総サイズ（GB）：`total_gb = param_billions * bytes_per_param`
  （$10^9$ パラメータ × `bytes_per_param` バイト ÷ $10^9$ = そのまま GB）
- 実効書込帯域：`effective_gbps = min(storage_cap_gbps, writers * per_writer_gbps)`
- 推定時間：`round(total_gb / effective_gbps, 2)` 秒

```text
writers = 4  (4 * 20 =  80 GB/s) < storage_cap (200 GB/s) -> writer-bound (80 GB/s)
writers = 16 (16 * 20 = 320 GB/s) > storage_cap (200 GB/s) -> storage-bound (200 GB/s)
```

Writer（並列に書くノード／プロセス）を増やしても、合計がストレージ側の帯域上限（`storage_cap_gbps`）に達した時点で頭打ちになります。

## 5. よくある落とし穴

1. **`1024**3` と `1e9` の混同**：`nccl-tests` やネットワーク機器の帯域表記は 10 進（GB/s = $10^9$ B/s）が基準です。
2. **`AllReduce` の係数 `2` の抜け**：`(n - 1) / n` だけだと `busbw` が半分になり、「性能が理論値の半分しか出ていない」と誤認します。
3. **`pfc_pause_pct == 5.0` や `busbw_ratio == 0.8` の境界ミス**：仕様はそれぞれ `>= 5.0`（異常）、`< 0.8`（異常）です。
4. **チェックポイント容量の過小評価**：BF16 のモデル重みは `2 bytes/param` ですが、Adam 等のオプティマイザ状態を含めると `12〜16 bytes/param` 以上に膨らみます。

## ポイント要約（日本語）

- **Scale-up vs Scale-out**：ノード内は **NVLink / NVSwitch**、ノード間は **InfiniBand / RoCEv2 (RDMA)** で低遅延・高帯域を確保する。
- **`algbw` と `busbw`**：`busbw = algbw * 2 * (n - 1) / n`（`n == 1` なら `0.0`）により、規模が違うクラスタでもリンク理論値と比較できる。
- **障害切り分け順**：`LinkDown` → `OpticsOrCableDegradation` → `CongestionOrPFCStorm`（`>= 5.0`）→ `TopologyOrRoutingBottleneck`（`< 0.8`）→ `Healthy`。
- **ストレージと GDS**：並列 FS 上のチェックポイント書込速度は `min(storage_cap_gbps, writers * per_writer_gbps)` で決まり、GDS は CPU バウンスバッファを削減する。
