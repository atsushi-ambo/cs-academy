# Distributed LLM Training: Data, Tensor, Pipeline Parallelism, and ZeRO Memory Math

Inference only needs a model's weights and the active KV cache. Training is much heavier: every step runs a forward pass, stores intermediate activations, computes backward gradients, and updates parameters with an optimizer. When a model reaches tens or hundreds of billions of parameters, even its **model state** (weights, gradients, optimizer states) overflows a single GPU.

This unit teaches the core memory equations and cluster partitioning strategies behind modern distributed LLM training: **ZeRO**, **data parallelism (DP)**, **tensor parallelism (TP)**, and **pipeline parallelism (PP)**.

## 1. Mixed-Precision AdamW Model State Math

Modern LLM training usually keeps compute in 16-bit floating point (FP16 or BF16) while maintaining optimizer accuracy in 32-bit floating point (FP32). For a model with `P` billion parameters (`P × 10^9`), each parameter consumes **16 bytes** of model state before sharding:

```text
+-----------------------------------+---------------+------------------+
| Component                         | Precision     | Bytes per param  |
+-----------------------------------+---------------+------------------+
| Weights (forward/backward)        | FP16 / BF16   |  2 B             |
| Gradients                         | FP16 / BF16   |  2 B             |
| Master weights copy               | FP32          |  4 B             |
| AdamW momentum (m)                | FP32          |  4 B             |
| AdamW variance (v)                | FP32          |  4 B             |
+-----------------------------------+---------------+------------------+
| Total model state (Stage 0)       | mixed         | 16 B             |
+-----------------------------------+---------------+------------------+
```

Using **decimal GB** (`1 GB = 10^9 bytes`), the `10^9` in `P` billion parameters cancels cleanly:

$$\text{Memory (decimal GB)} = P \times \text{bytes\_per\_param}$$

So a 7B model needs `7 × 16 = 112 GB` of model state alone, and a 70B model needs `70 × 16 = 1,120 GB`—well beyond any single accelerator's VRAM.

> **Why keep FP32 master weights?** When a learning rate is small (for example `1e-4`), tiny weight updates added directly to a BF16 or FP16 tensor can round to zero. Storing **master weights** in FP32 preserves small updates across steps.

## 2. ZeRO: Sharding Redundant State Across DP Ranks

Standard **data parallelism** (DP) replicates the entire 16 bytes/param model state on every GPU, splits each global batch across GPUs, and averages gradients with **all-reduce**. That scales throughput, not model size.

The **Zero Redundancy Optimizer (ZeRO)** removes duplication by partitioning model state across `dp_size` data-parallel ranks:

```text
Stage 0 (Replicated) : [  W  |  G  |     Opt (12B)     ]  -> 16 * P
Stage 1 (Shard Opt)  : [  W  |  G  | Opt/dp ]             -> (4 + 12/dp) * P
Stage 2 (Opt + Grad) : [  W  | G/dp| Opt/dp ]             -> (2 + 14/dp) * P
Stage 3 (Full Shard) : [W/dp | G/dp| Opt/dp ]             -> (16/dp) * P
```

| Model | `dp_size` | Stage 0 (GB) | Stage 1 (GB) | Stage 2 (GB) | Stage 3 (GB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 7B | 4 | 112.0 | 49.0 | 38.5 | 28.0 |
| 7B | 8 | 112.0 | 38.5 | 26.25 | 14.0 |
| 70B | 64 | 1,120.0 | 293.12 | 155.31 | 17.5 |

Notice the communication tradeoff:
- **Stage 1** adds minimal extra communication while cutting the largest slice (12B optimizer state) by `dp_size`.
- **Stage 2** replaces gradient **all-reduce** with **reduce-scatter** (each rank only keeps the gradient shard it owns) plus parameter **all-gather** after the step.
- **Stage 3** shrinks per-GPU model state all the way to `16 / dp_size` bytes/param, but every forward and backward layer must **all-gather** weights on demand and immediately discard non-owned shards.

## 3. 3D Parallelism: Combining TP, PP, and DP

ZeRO shards across DP ranks, yet very large models also require splitting each single forward pass to reduce activation memory and fit tight latency budgets. That yields **3D parallelism**:

```text
Cluster (64 GPUs = TP=4 x PP=2 x DP=8)

  Node A (8 GPUs, high-bandwidth intra-node links)
  +----------------------------------------+----------------------------------------+
  | Stage 0: [GPU0][GPU1][GPU2][GPU3] (TP) | Stage 1: [GPU4][GPU5][GPU6][GPU7] (TP) |
  +----------------------------------------+----------------------------------------+
                    |                                         |
                    +--- activations cross PP boundary -------+
                                                              |
  (8 identical TP x PP model replicas communicate gradients via DP over inter-node fabric)
```

- **Tensor parallelism (TP)** slices weight matrices inside each layer (for example column- and row-parallel linear projections). Every layer triggers collectives such as **all-reduce** on the critical path, so TP belongs strictly on fast intra-node interconnects.
- **Pipeline parallelism (PP)** places consecutive transformer layers onto separate GPU stages. Only the boundary activation tensor crosses between stages, so PP is far more tolerant of inter-node latency.
- **Data parallelism (DP)** clones the `(TP × PP)` model replica across the remaining GPUs:

  $$\text{replica\_gpus} = TP \times PP, \qquad DP = \frac{\text{total\_gpus}}{TP \times PP}$$

  For a valid mesh, `total_gpus` must be evenly divisible by `TP × PP`.

## 4. Pipeline Bubbles: GPipe and 1F1B Math

In pipeline parallelism, a global mini-batch is split into `m` **microbatches** fed sequentially through `p` stages. During startup (filling the pipe) and drain (emptying the pipe), stages sit idle. That wasted capacity is the **pipeline bubble**.

```text
Stages (p=4), Microbatches (m=4) — GPipe timeline

S0: [F0][F1][F2][F3][  ][  ][  ][B3][B2][B1][B0]
S1: [  ][F0][F1][F2][F3][  ][B3][B2][B1][B0][  ]
S2: [  ][  ][F0][F1][F2][F3][B3][B2][B1][  ][  ]
S3: [  ][  ][  ][F0][F1][F2][F3][B3][B2][B1][B0]   (idealized contiguous view)

Per stage: m work slots + (p - 1) bubble slots  ==>  bubble = (p - 1) / (m + p - 1)
```

Whether you run GPipe (all forwards then all backwards) or 1F1B (one-forward-one-backward to cap peak activation memory via earlier backward frees), the steady-state bubble fraction formula is identical:

$$\text{bubble} = \frac{p - 1}{m + p - 1}$$

- When `p = 1`, there are no stage handoffs, so `bubble = 0.0`.
- When `p = 4, m = 4`, `bubble = 3 / 7 ≈ 0.4286` (42.86% idle time!).
- When `p = 4, m = 12`, `bubble = 3 / 15 = 0.2000` (20% idle time).
- When `p = 8, m = 32`, `bubble = 7 / 39 ≈ 0.1795`.

Rule of thumb: keep `m` significantly larger than `p` (often `m >= 4 * p`) so the bubble stays small while using **activation checkpointing** if activation memory tightens.

## 5. Common Mistakes to Avoid

1. **Confusing Stage 1 and Stage 2 constants**: Stage 1 shards 12B (`4 + 12 / dp`), while Stage 2 shards 14B (`2 + 14 / dp`). Swapping them misestimates VRAM by `2 * (1 - 1/dp) * P` GB.
2. **Dropping `p - 1` from the bubble denominator**: Writing `(p - 1) / m` breaks completely when `m < p - 1` (producing numbers above 100%).
3. **Accepting booleans as integers in Python**: `isinstance(True, int)` is `True` in Python! Always reject `bool` explicitly when validating `dp_size`, `zero_stage`, `num_stages`, `microbatches`, and GPU counts.
4. **Ignoring mesh divisibility**: A `total_gpus = 24, tp = 4, pp = 4` plan cannot form whole replicas because `24 % 16 != 0`.

## ポイント要約（日本語）

- **混合精度 AdamW のモデル状態**：重み 2B（FP16/BF16）＋勾配 2B（FP16/BF16）＋オプティマイザ状態 12B（FP32の**マスター重み**・m・v）で、合計 **16 bytes/param**。10進GB換算では `P(十億) × bytes/param` がそのまま GB になる（例：7B モデルは 112 GB）。
- **ZeRO の4段階**：DPランク間で重複メモリを分割する。Stage 1 は `(4 + 12/dp) * P`、Stage 2 は `(2 + 14/dp) * P`、Stage 3 は `(16/dp) * P`。Stage 3 は省メモリだが、**AllGather**（重みの復元）と **ReduceScatter**（勾配の分散集計）の通信負荷が増える。
- **3次元並列（TP / PP / DP）**：**テンソル並列（TP）**は層ごとの同期が頻繁なため高帯域のノード内リンクに限定し、**パイプライン並列（PP）**はステージ境界のアクティベーション通信のみのためノード間にも配置できる。`total_gpus` は必ず `TP × PP` で割り切れる必要がある。
- **パイプラインバブル率**：GPipe / 1F1B ともに `(p - 1) / (m + p - 1)`。ステージ数 `p` に対して**マイクロバッチ**数 `m` を十分に大きくしないとアイドル時間が肥大化する。
- **実装時の落とし穴**：Python では `bool` が `int` のサブクラスなので、引数検証で `isinstance(x, bool)` を明示的に弾くこと。
