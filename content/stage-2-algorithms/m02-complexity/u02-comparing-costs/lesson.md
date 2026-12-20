# Comparing O(n), O(n log n), O(n^2) with real timings

Imagine an alert system that checks `n` events. It can make one scan (`O(n)`), one scan for each halving level (`O(n log n)`), or one scan for each event (`O(n²)`). In this model, each scan visits `n` items.

## Mental model

**Operation counts** measure the algorithm's mathematical scaling law, while a **stopwatch (`time.perf_counter`)** measures one concrete run on one machine (including Python startup, memory allocation, and OS noise). Counts tell you *why* a curve bends; timings confirm it in practice once `n` is large enough to outweigh fixed setup.

| `n` | One scan `O(n)` | One scan per halving `O(n log₂ n)` | All pairs `O(n²)` |
| --- | --- | --- | --- |
| `4` | 4 | 8 | 16 |
| `8` | 8 | 24 | 64 |
| `16` | 16 | 64 | 256 |
| `1,024` | 1,024 | 10,240 | 1,048,576 |

```text
Halving levels for n = 16:
level 0: [16 items]              -> 16 visits
level 1: [8] + [8]               -> 16 visits
level 2: [4] + [4] + [4] + [4]   -> 16 visits
level 3: [2] × 8                 -> 16 visits
stop at size 1 (4 halvings = log₂ 16) -> 4 × 16 = 64 visits
```

## Worked trace

Trace `round_visits(n)` where we halve `n` with `n //= 2` until `n <= 1`, scanning the original `N = 10` events each round:

- Start `size = 10` (`> 1`): scan `10` items, halve to `5`.
- `size = 5` (`> 1`): scan `10` items, halve to `2`.
- `size = 2` (`> 1`): scan `10` items, halve to `1`.
- `size = 1`: stop. Total = 3 rounds × 10 = 30 visits (`⌊log₂ 10⌋ = 3`).

## Common mistakes and edge cases

- **Trusting tiny benchmarks:** At `n = 20`, setup overhead can make `O(n²)` look as fast as `O(n log n)`. Test doubling `n` at larger sizes (`1,000 -> 2,000 -> 4,000`).
- **Assuming `log₂ n` only works for powers of two:** Integer floor halving `n //= 2` works for any `n >= 1`, taking `⌊log₂ n⌋` levels.
- **Confusing `O(log n)` with `O(n log n)`:** Halving alone is `O(log n)`; scanning all `n` items *at every level* multiplies it to `O(n log n)`.
- **Edge cases (`n = 0`, `n = 1`):** At `n <= 1`, zero halvings happen.

## Interview takeaway

When an algorithm halves work repeatedly while doing a linear pass per level (like merge sort), its cost is `O(n log n)`. Doubling `n` multiplies `O(n)` by ~2×, `O(n log n)` by slightly more than 2×, and `O(n²)` by ~4×.

## ポイント要約（日本語）

- **3つの成長率の比較**：`O(n)` は1回の走査、`O(n log n)` は半分にする段数（`log₂ n` 段）× 全要素の走査、`O(n²)` は全ペアの総当たり。
- **計測と回数の役割分担**：実測時間（`time.perf_counter()`）は環境や初期化コストの影響を受けるため、入力を2倍にしたときの**処理回数と時間の倍率**で成長クラスを確かめる。
- **奇数や最小入力**：`n = 10` のような奇数でも `// 2` で `⌊log₂ n⌋` 回で 1 に達する（`n <= 1` は 0 回）。
