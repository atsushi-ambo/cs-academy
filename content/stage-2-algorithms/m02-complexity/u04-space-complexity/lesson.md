# Space complexity: counting the memory an algorithm needs

Memory is like space on a work table. Count the **peak** space you need at one moment, not the sum of everything allocated over time. **Extra space** (auxiliary space) excludes the original input and required output.

## Mental model

Stack frames and scratch lists sit on a desk while active and leave when a call returns. Space complexity measures the **maximum simultaneous footprint** on that desk.

| Job on `n` items | Auxiliary space | Total space | Why |
| --- | --- | --- | --- |
| Running count in a loop | `O(1)` | `O(n)` | Fixed variables only |
| Scratch list of size `n` | `O(n)` | `O(n)` | One extra list |
| Index recursion (no copy) | `O(n)` | `O(n)` | `n` active frames of `O(1)` |
| Slice recursion `values[1:]` | `O(n²)` | `O(n²)` | Slices `n-1, ..., 1` live together |

```text
Index recursion (O(n) space):     Slice recursion (O(n²) space):
frame(i=0) -> holds i=0           frame([10,20,30,40])  4 slots live
  frame(i=1) -> holds i=1           frame([20,30,40])   + 3 slots live
    frame(i=2) -> holds i=2           frame([30,40])    + 2 slots live
      frame(i=3) -> holds i=3           frame([40])     + 1 slot live
Total live: 4 frames (O(n))       Peak live slots: 4+3+2+1 = 10 (O(n²))
```

## Worked trace

For `values = [10, 20, 30, 40]` (`n = 4`):

- **Slicing (`held(values[1:])`):** Frame 0 holds 4 items, frame 1 holds 3, frame 2 holds 2, frame 3 holds 1. At peak depth, `4 + 3 + 2 + 1 = 10` slots are live at once -> `n(n + 1) / 2 = O(n²)`.
- **Index (`count_ones(values, i)`):** All frames share one `values` list and hold only integer `i` -> `O(n)` stack frames.
- **Loop:** Updates one index in place -> `O(1)` extra space.

## Common mistakes and edge cases

- **Forgetting stack frames:** Recursion `n` levels deep still uses `O(n)` space even with zero new lists.
- **Summing sequential buffers:** Two temporary size-`n` lists used one after another have `O(n)` peak space, not `O(2n)`.
- **Silent mutation:** In-place loops (`clear_negative`) save space by modifying the caller's list.
- **Edge case (`n = 0`):** Empty input still uses `O(1)` base frame space.

## Interview takeaway

State whether you mean **auxiliary** or **total** space, include recursion depth `O(depth)`, and replace `arr[1:]` slicing with an index to avoid `O(n²)` memory overhead.

## ポイント要約（日本語）

- **ピーク時で測る**：累計ではなく、同時に生存しているメモリ（変数・一時配列・スタックフレーム）の最大値を見る。
- **補助領域（auxiliary space）**：元の入力と必須の出力を除いた追加作業領域を指す。
- **スライス再帰の罠**：添字渡しなら深さ分の `O(n)` で済むが、`values[1:]` は全階層のコピーが同時に残り `O(n²)` になる。
