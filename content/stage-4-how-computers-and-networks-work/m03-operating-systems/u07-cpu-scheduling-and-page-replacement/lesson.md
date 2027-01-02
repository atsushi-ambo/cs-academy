# OS Internals: CPU Scheduling and Page Replacement

When you run a browser, music player, and terminal at the same time, an operating system (OS) kernel quietly arbitrates **two scarce resources** over and over:

1. **CPU time** — decided by the **CPU scheduler** (`Round Robin`, `SJF`, `MLFQ`).
2. **Physical memory frames** — decided by the **page replacement** policy (`FIFO`, `LRU`, `OPT`).

This unit brings together core ideas from MIT 6.1810, *Operating Systems: Three Easy Pieces* (OSTEP), and UC Berkeley CS 162 so you can simulate and compare both subsystems directly in Python.

## Two Metrics That Pull Against Each Other

Before writing a scheduler, ask what "good" means:
- **Turnaround time**: `completion_time - arrival_time`. Batch workloads care about making the average turnaround time as small as possible.
- **Response time**: `first_run_time - arrival_time`. Interactive apps care about responding immediately when you press a key.

```text
FIFO:  [--------- A (10) ---------][B(2)][C(2)]
       Completion: A=10, B=12, C=14  -> avg turnaround = 12.00

SJF:   [B(2)][C(2)][--------- A (10) ---------]
       Completion: B=2,  C=4,  A=14  -> avg turnaround =  6.67
```

That dramatic jump (`12.00 -> 6.67`) comes from removing the **convoy effect**: in FIFO, short jobs `B` and `C` both pay the full wait penalty of long job `A`. Under **non-preemptive Shortest Job First (SJF)**, when all jobs arrive at `t = 0`, sorting jobs by ascending burst time is mathematically optimal for average turnaround time.

Wait — why not always use SJF? First, kernels rarely know a job's exact future burst length. Second, a steady stream of short jobs can starve a long job forever. That is where **preemption** and **Round Robin** come in.

## Round Robin and the Ready Queue

**Round Robin** maintains a FIFO **ready queue** and enforces a maximum slice called the **time quantum** (`q`).

```text
Ready queue (q = 2):
  t=0..2: pop A (rem 5 -> 3) -> re-queue A at back
  t=2..4: pop B (rem 2 -> 0) -> DONE! record ('B', 4)
  t=4..6: pop A (rem 3 -> 1) -> re-queue A at back
  t=6..7: pop A (rem 1 -> 0) -> DONE! record ('A', 7)

Timeline:
  | A | B | A |A|
  0   2   4   6 7
```

Notice what happens at `t = 6..7`: job `A` only needs `1` unit even though `quantum = 2`. Using `run = min(rem, quantum)` makes `A` yield immediately once finished instead of idling the CPU for the leftover tick.

Choosing `quantum` is a classic engineering tradeoff:
- **Too small**: snappy response time, but real CPUs waste cycles on context switches (saving registers, flushing caches/TLBs).
- **Too large**: low overhead, but Round Robin collapses into FIFO and revives the convoy effect.

Real schedulers (Linux CFS/EEVDF, BSD/xv6 refinements, and OSTEP's MLFQ) mix priorities and dynamic time slices to balance both metrics.

## Page Replacement: Picking a Victim Frame

In virtual memory (`s4.m03.u02`), physical RAM holds only `capacity` page frames. When the CPU references a page that is not resident, the MMU triggers a **page fault**, and the OS loads the page from disk or swap. Once RAM is full, the kernel must pick one victim frame to evict.

| Policy | Victim rule | Real-world status |
| --- | --- | --- |
| **FIFO** | Oldest loaded page | Simple, but can evict heavily used pages and suffers **Belady's anomaly** |
| **LRU** | Page unused for the longest time | Strong locality approximation; kernels approximate it with Clock/second-chance |
| **OPT** | Page whose next use is farthest away (or never) | Theoretical lower bound; requires knowing the future |

### Trace: FIFO vs LRU vs OPT on `[1, 2, 1, 3, 1, 2, 3, 1]` (capacity 2)

Let us trace **FIFO** (queue order = load order; hits do NOT move a page):

| Step | Page | Action | Resident (oldest -> newest) | Faults |
| ---: | ---: | --- | --- | ---: |
| 1 | 1 | miss | `[1]` | 1 |
| 2 | 2 | miss | `[1, 2]` | 2 |
| 3 | 1 | hit | `[1, 2]` | 2 |
| 4 | 3 | miss (evict 1!) | `[2, 3]` | 3 |
| 5 | 1 | miss (evict 2) | `[3, 1]` | 4 |
| 6 | 2 | miss (evict 3) | `[1, 2]` | 5 |
| 7 | 3 | miss (evict 1) | `[2, 3]` | 6 |
| 8 | 1 | miss (evict 2) | `[3, 1]` | 7 |

Now wait — let's be exact! Check step 4 above: `1` was loaded FIRST even though step 3 just touched it! Under **LRU**, step 3 moves `1` to the back (`[2, 1]`), so step 4 evicts `2` instead of `1`, saving faults whenever a program exhibits **temporal locality**.

> Note on **Belady's anomaly**: for FIFO, adding *more* frames can occasionally cause *more* faults! On `[1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]`, FIFO suffers **9 faults** with 3 frames and **10 faults** with 4 frames. Stack-based policies like LRU and OPT never suffer from Belady's anomaly.

## Common Implementation Traps

1. **Re-queuing finished jobs in Round Robin**: Writing `if rem >= 0:` puts a zero-work job back into the deque forever. Only re-queue when `rem > 0`.
2. **Turning LRU into FIFO by forgetting hits**: Using `OrderedDict` without calling `cache.move_to_end(p)` on a hit silently behaves like FIFO.
3. **Validating edge inputs late**: Always raise `ValueError` for `quantum <= 0`, `capacity <= 0`, or unknown `policy` names before returning early on empty lists.
4. **Assuming module-level imports in standalone graders**: Keep imports (`from collections import deque, OrderedDict`) inside each function body when writing modular solutions that may be extracted individually.

## ポイント要約（日本語）

- **CPUスケジューリングの2指標**：バッチ処理では平均**ターンアラウンドタイム**（完了までの時間）、対話型アプリでは**レスポンスタイム**（最初の反応までの時間）が重要。
- **コンボイ効果とSJF**：長いジョブが先頭に来ると後続の短いジョブ全員の待ち時間が悪化する。全員が `t=0` 到着なら、非プリエンプティブ **SJF（Shortest Job First）** が平均ターンアラウンドタイム最小になる。
- **ラウンドロビン（Round Robin）**：**タイムクォンタム**ごとにレディキューの前後を回すプリエンプティブ方式。クォンタムが小さすぎるとコンテキストスイッチのオーバーヘッドが増え、大きすぎるとFIFOに近づく。
- **ページ置換（Page Replacement）**：RAM枠が満杯のとき追い出すページを選ぶ方針。**FIFO** は古い順だがホットなページを追い出す欠点と**ベラディの異常**がある。**LRU** は最近最も使われていないページを追い出し、実世界のOS（Clock法など）の基礎となる。**OPT（Beladyの最適法）** は未来を知る必要があるため理論値（ベンチマーク）として使われる。
- **実装の落とし穴**：ラウンドロビンで `rem > 0` を `>= 0` にすると無限ループになる。LRUでヒット時に `move_to_end` を忘れるとFIFOと同じ結果になる。
