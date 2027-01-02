# Sequence Dynamic Programming: LCS, Edit Distance, and LIS

Dynamic programming shines whenever a global sequence question decomposes cleanly into overlapping **prefix subproblems**. In MIT's **6.006**, three classic problems anchor this family: **Longest Common Subsequence (LCS)**, **Levenshtein Edit Distance**, and **Longest Increasing Subsequence (LIS)**. Together they power tools you use every day—`git diff`, spell-checkers, DNA **sequence alignment**, and version-control merge algorithms.

## 1. Longest Common Subsequence (LCS)

A **subsequence** keeps the relative order of elements while allowing gaps. For example, `"ace"` is a subsequence of `"abcde"`, whereas `"aec"` is not.

Given two sequences `a` (length `m`) and `b` (length `n`), define `dp[i][j]` as the LCS length of prefixes `a[:i]` and `b[:j]`:

```text
Base case:   dp[0][j] = 0,  dp[i][0] = 0
Recurrence:  if a[i-1] == b[j-1]:
                 dp[i][j] = dp[i-1][j-1] + 1
             else:
                 dp[i][j] = max(dp[i-1][j], dp[i][j-1])
```

Think visually about the grid cell `(i, j)`. Here is the table for `a = "abc"` and `b = "ac"`:

```text
        ""   a   c
   ""    0   0   0
    a    0   1   1
    b    0   1   1
    c    0   1   2   <-- final answer: 2 ("ac")
```

Notice each cell only looks at three neighbors: **up** (`dp[i-1][j]`), **left** (`dp[i][j-1]`), and **diagonal up-left** (`dp[i-1][j-1]`). Because we only ever read the previous row while filling the current row, we can compress memory from O(m · n) down to O(min(m, n)) using a single **rolling array** `dp` plus one scalar variable `prev` saving the overwritten diagonal value!

## 2. Levenshtein Edit Distance

Whereas LCS maximizes matches, **edit distance** (**Levenshtein distance**) minimizes the number of single-element edits needed to convert `source` into `target`:

- **Insert** a character (cost 1) → look left: `dp[i][j-1] + 1`
- **Delete** a character (cost 1) → look up: `dp[i-1][j] + 1`
- **Replace** a character (cost 1) → look diagonal: `dp[i-1][j-1] + 1`
- **Match** (cost 0) → look diagonal: `dp[i-1][j-1]`

Crucial difference from LCS: **row 0 and column 0 are NOT zero**! Converting `"cat"` (length 3) into `""` requires 3 deletions, so `dp[3][0] = 3`. Converting `""` into `"dog"` requires 3 insertions, so `dp[0][3] = 3`.

Here is the complete grid for `"flaw"` → `"lawn"`:

```text
        ""   l   a   w   n
   ""    0   1   2   3   4
    f    1   1   2   3   4
    l    2   1   2   3   4
    a    3   2   1   2   3
    w    4   3   2   1   2   <-- distance = 2 (delete f, insert n)
```

Real-world connection: fuzzy search bars, spell checkers, and DNA mutation analysis rely on this exact **recurrence relation**. Note that standard Levenshtein treats swapping adjacent letters (`"ab"` → `"ba"`) as cost **2**, not 1 (single-cost swaps belong to Damerau-Levenshtein distance).

## 3. Longest Increasing Subsequence (LIS) in O(n log n)

Given a list of numbers `nums`, we want the length of the longest **strictly increasing** subsequence (every element strictly larger than the previous: `nums[i1] < nums[i2] < ... < nums[ik]`).

The straightforward DP takes O(n²) time: for each `i`, scan all `j < i` with `nums[j] < nums[i]`. For `n = 100,000`, O(n²) performs billions of steps and times out.

The classic O(n log n) **patience-sorting** trick maintains a sorted **tails array**:

> **Invariant:** `tails[k]` is the *smallest possible ending value* of any strictly increasing subsequence of length `k + 1` found so far.

Let's trace `nums = [3, 5, 1, 6]`:

| Next `x` | `bisect_left(tails, x)` | Action | `tails` after |
| ---: | ---: | --- | --- |
| `3` | `0` | append | `[3]` |
| `5` | `1` | append | `[3, 5]` |
| `1` | `0` | replace `tails[0]` | `[1, 5]` |
| `6` | `2` | append | `[1, 5, 6]` |

Look closely at row 3: `[1, 5]` is **not** a subsequence of `[3, 5, 1]`! Why is the algorithm still 100% correct? Because replacing `3` with `1` only makes it *easier* to extend length 1 in the future, while leaving `tails[1] = 5` untouched to remember that a valid length-2 subsequence (`[3, 5]`) already exists. So `len(tails)` is always the exact LIS length!

### `bisect_left` vs `bisect_right`

- Use **`bisect_left`** for **strictly increasing** (`<`): duplicate values overwrite an equal entry in place instead of extending the array.
- Use `bisect_right` only if the problem asks for *non-decreasing* (`<=`).

## Complexity Summary

| Problem | Naive / 2D DP Time | Optimized Space | Best Time |
| --- | --- | --- | --- |
| LCS | O(m · n) | O(min(m, n)) | O(m · n) |
| Edit Distance | O(m · n) | O(min(m, n)) | O(m · n) |
| LIS | O(n²) | O(n) | O(n log n) |

## Common Mistakes to Watch Out For

1. **Zero-initializing edit distance borders**: Setting `dp[i][0] = 0` makes deleting characters free and produces wildly wrong answers (especially when either input is `""`).
2. **Overwriting the diagonal in a rolling array**: In 1D LCS/edit distance, if you update `dp[j]` before saving its previous value into `prev`, the next column `j + 1` reads the *new* row instead of the diagonal from the *previous* row.
3. **Using `bisect_right` for strict LIS**: On `[2, 2, 2]`, `bisect_right` wrongly returns length `3` instead of `1`.
4. **Assuming inputs to LCS are always strings**: Strings, lists, and tuples all support `len()` and iteration—write your code cleanly so it works on any sequence!

## ポイント要約（日本語）

- **接頭辞部分問題（prefix subproblem）**：LCSと編集距離はともに2つの列の先頭 `i` 文字・`j` 文字を比較する2次元DPで定式化できる。
- **LCSの遷移**：文字が一致したら左上から `+1`、不一致なら上と左の最大値を取る。境界はすべて `0`。
- **編集距離（Levenshtein距離）の遷移**：一致ならコスト0、不一致なら削除（上）・挿入（左）・置換（左上）の最小値に `+1`。境界は **`dp[i][0] = i`, `dp[0][j] = j`** と初期化するのが必須。
- **ローリング配列のコツ**：1次元配列に圧縮するときは、上書きする前の `dp[j]` を一時変数 `saved` に退避し、次の列の左上（`prev`）として渡す。
- **O(n log n) の LIS**：`tails[k]` に「長さ `k+1` の増加部分列における最小の末尾」を保持する。`tails` 自体は元の部分列とは限らないが、長さ `len(tails)` は常に正確になる。**狭義単調増加には `bisect_left`** を使うこと。
