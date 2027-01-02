# LLM Inference Serving Systems: Continuous Batching, PagedAttention, and Disaggregated Prefill

Optimizing a single model forward pass (quantization, flash kernels, GQA) is only half of production LLM serving. The other half is **systems scheduling and memory management**: packing hundreds of variable-length requests onto shared GPUs without running out of VRAM or breaking tail-latency SLOs.

This unit covers the three pillars of modern LLM serving systems: **PagedAttention**, **continuous batching**, and **disaggregated prefill** alongside **TTFT/TPOT SLO evaluation**.

## 1. PagedAttention: Virtual Memory for the KV Cache

Each incoming request starts with a prompt and generates tokens one by one until it hits a stop token or max-length limit. Because output length is unknown up front, naive serving systems pre-allocate one contiguous KV cache slot for `max_seq_len` per request. Most of that reservation goes unused (internal fragmentation), and awkward gaps prevent new requests from fitting (external fragmentation).

**PagedAttention** solves this just like an OS virtual memory subsystem:

```text
Request A (33 tokens, block_size=16)       Physical KV Block Pool
Logical Block Table                        +------+------+------+------+
  [0] -----------------------------------> | P#02 | P#00 | P#05 | P#01 |
  [1] -------------------------------------------> |      |      |
  [2] (1 token used, 15 wasted) -------------------------+      |
                                                                |
Request B (shares 16-token system prompt prefix)                |
  [0] -----> P#02 (shared, ref_count=2 via prefix caching!)     |
  [1] --------------------------------------------------------->+
```

- **Fixed-size blocks** (`block_size`, commonly 16 tokens) are allocated on demand as sequences grow.
- Physical blocks can live **anywhere** in the GPU pool; the **block table** translates logical block index to physical block ID.
- For any sequence of length `seq_len`:

$$\text{blocks} = \begin{cases} 0 & \text{if } \text{seq\_len} = 0 \\ \lceil \text{seq\_len} / \text{block\_size} \rceil & \text{otherwise} \end{cases}$$

$$\text{wasted\_slots} = \text{blocks} \times \text{block\_size} - \text{seq\_len}$$

Because only the final block can be partially full, **internal fragmentation** is strictly bounded to at most `block_size - 1` tokens per sequence!

| `seq_len` | `block_size` | `blocks` | Allocated slots | `wasted_slots` | Waste % |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 16 | 0 | 0 | 0 | 0.0% |
| 16 | 16 | 1 | 16 | 0 | 0.0% |
| 17 | 16 | 2 | 32 | 15 | 46.9% |
| 32 | 16 | 2 | 32 | 0 | 0.0% |
| 33 | 16 | 3 | 48 | 15 | 31.2% |
| 65 | 16 | 5 | 80 | 15 | 18.8% |

As a bonus, indirect block tables enable:
- **Prefix caching**: multiple requests with the same system prompt share read-only physical KV blocks instead of recomputing and storing duplicates.
- **Copy-on-write**: forked sequences (e.g., parallel sampling or beam search) share blocks until one branch writes into a block, triggering a lazy copy.

## 2. Continuous Batching (Iteration-Level Scheduling)

Under **static batching**, once a batch enters execution, no new request can join until the **longest** request in that batch finishes. Shorter requests leave empty padding slots idling on the GPU.

**Continuous batching** schedules at the granularity of a single decode step (**iteration-level scheduling**):

```text
Requests ready at tick 0: a (2 steps), b (4 steps), c (1 step), max_batch_size = 2

Static batching (5 ticks):
  Tick 1: [ a | b ]
  Tick 2: [ a | b ]   <- a finishes; slot sits IDLE!
  Tick 3: [ . | b ]   <- wasted slot
  Tick 4: [ . | b ]   <- wasted slot, b finishes
  Tick 5: [ c | . ]   <- c finally runs alone

Continuous batching (4 ticks):
  Tick 1: [ a | b ]
  Tick 2: [ a | b ]   <- a finishes (completion_tick["a"] = 2)
  Tick 3: [ c | b ]   <- c backfills freed slot (completion_tick["c"] = 3)!
  Tick 4: [ . | b ]   <- b finishes (completion_tick["b"] = 4)
```

Exact simulation rule per tick:
1. Fill empty slots in `active` up to `max_batch_size` using waiting requests in arrival order.
2. Increment `tick` by 1 and decrement every active request's remaining decode steps by 1.
3. For each request reaching `0`, record `completion_tick[id] = tick` and remove it from `active`.
4. Freed slots are backfilled at the start of the **next** tick.

## 3. Serving SLOs: TTFT, TPOT, and Nearest-Rank p95

Serving throughput only matters if latency stays within user-facing **service level objectives (SLOs)**:

- **TTFT (Time to First Token)**: latency from request arrival until the first token streams out. Driven by queueing plus compute-bound prompt **prefill**.
- **TPOT (Time Per Output Token)**: latency per generated token after the first token. Driven by memory-bandwidth-bound **decode**.

A single slow outlier is hidden by an average, so production systems measure tail percentiles such as p95. The **nearest-rank p95** for a sorted list of length `n` is:

$$\text{idx} = \lceil 0.95 \times n \rceil - 1, \qquad p_{95} = \text{sorted\_vals}[\text{idx}]$$

A batch of measurements satisfies the SLO if and only if **both** conditions hold:

```python
meets_slo = p95_ttft_ms <= ttft_slo_ms and p95_tpot_ms <= tpot_slo_ms
```

Watch the subtle 1-based vs 0-based bug: for `n = 20`, `0.95 * 20 = 19.0`. The 19th smallest value sits at Python index `18` (`19 - 1`), not `19`.

## 4. Disaggregated Prefill: Isolating Compute vs Bandwidth

Even with PagedAttention and continuous batching, mixing a long prompt prefill (say 4,000 input tokens) into a batch of active decode requests causes a painful spike in **TPOT**: every co-scheduled user freezes while the GPU crunches the large prompt matrix multiplications.

**Disaggregated prefill** splits the serving fleet into two specialized pools:

```text
Incoming request
      |
      v
+-----------------------+    KV block transfer    +-----------------------+
|   Prefill Workers     | ----------------------> |    Decode Workers     |
|   (compute-bound)     |    (high-speed link)    | (memory-BW-bound)     |
|   optimizes TTFT      |                         | optimizes TPOT        |
+-----------------------+                         +-----------------------+
```

- Prefill pools scale independently to keep **TTFT** low during prompt bursts.
- Decode pools stay tightly packed with continuous batches and steady **TPOT**, free from prefill interference.
- The tradeoff is extra orchestration and network bandwidth to ship KV cache blocks from prefill to decode nodes—making it worthwhile mainly when prompts are long or SLO targets are strict.

## 5. Common Mistakes to Avoid

1. **Using floor division for block allocation**: `seq_len // block_size` drops the partial tail block! Always use ceiling division `(seq_len + block_size - 1) // block_size` (with `0` returning `0`).
2. **Backfilling within the same tick**: A request that finishes at tick 2 vacates its slot for tick **3**, not tick 2.
3. **Mutating caller request lists**: Always copy `(id, decode_steps)` out of `requests` so repeated calls see the original inputs.
4. **Off-by-one percentile indexing**: Using `int(0.95 * n)` without `- 1` skips one slot upward on exact multiples like `n = 20` and `n = 100`.
5. **Passing empty lists to SLO checks**: Raise `ValueError` immediately if `ttft_ms_list` or `tpot_ms_list` is empty instead of letting an `IndexError` leak.

## ポイント要約（日本語）

- **PagedAttention**：KVキャッシュを固定長の非連続ブロックに分割し、**ブロックテーブル**で論理番号を物理ブロックへ写像する。**内部断片化**は最終ブロック内の最大 `block_size - 1` トークン以下に抑えられる。
- **プレフィックスキャッシュとコピーオンライト**：ブロック単位の参照共有により、共通のシステムプロンプトを再計算・重複保存せずに再利用でき、分岐時の書き込みだけ複製する。
- **連続バッチング（イテレーション単位スケジューリング）**：デコード1ステップごとに完了リクエストを排出し、空いた枠を次のティックで待ち行列の先頭から即座に埋めるため、**静的バッチング**の遊休時間を大きく削減できる。
- **TTFT / TPOT と p95 SLO**：**TTFT**（初回トークン遅延・計算律速）と **TPOT**（1トークンあたり生成遅延・メモリ帯域律速）の両方について、**最近傍順位法** `sorted_vals[ceil(0.95 * n) - 1]` で p95 を算出し、両方が閾値以下のときのみ SLO 達成となる。
- **分離プリフィル（Disaggregated Prefill）**：長いプロンプトのプリフィルが同じGPU上のデコードに割り込むと TPOT が悪化するため、プリフィル専用プールとデコード専用プールを分けて KV ブロックを転送する。
