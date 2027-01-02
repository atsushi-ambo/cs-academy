# What is Computer Science? Computational Thinking and Algorithms

Welcome to your very first step in computer science! You do not need any math tricks or prior coding experience here. At its heart, computer science is simply **structured problem solving**: taking a question you care about and turning the path to an answer into steps clear enough for a computer to follow without guessing.

## The Input -> Algorithm -> Output Box

Whenever you use an app, imagine a small box on your desk. You drop information into the left side (**input**), a recipe inside the box transforms it (**algorithm**), and a result drops out the right side (**output**).

```text
+----------+     +---------------------------+     +-----------+
|  Input   | --> |         Algorithm         | --> |  Output   |
|  (data)  |     |  (clear step-by-step plan)|     | (result)  |
+----------+     +---------------------------+     +-----------+
```

Examples are everywhere:
- A map app takes *start & destination* -> finds the shortest route -> outputs *turn-by-turn directions*.
- A ticket kiosk takes *visitor age* -> checks fare rules -> outputs *ticket price*.
- A search bar takes *a song title* -> scans an ordered list -> outputs *the matching track*.

Once you start seeing problems as **Input -> Algorithm -> Output**, coding stops feeling like magic spells and starts feeling like building helpful machines.

## Linear Scan vs Halving Search

Not all algorithms are equally fast. Imagine a giant **1,024-page** printed recipe binder sorted alphabetically by dish name, and you want to find *Yakisoba*.

- **Linear scan**: Start on page 1, turn to page 2, then page 3… If *Yakisoba* sits at the very back, you turn all **1,024** pages.
- **Halving search**: Open straight to the middle (page 512). You see *Miso Soup*, so you know *Yakisoba* cannot be in the first half. You tear the problem in half mentally and keep only pages 513–1,024. Repeat.

| Pages in binder | Linear scan (worst case) | Halving search (worst case) |
| --- | ---: | ---: |
| 16 | 16 checks | 4 checks |
| 64 | 64 checks | 6 checks |
| 1,024 | 1,024 checks | 10 checks |
| 1,000,000 | 1,000,000 checks | 19 checks |

Doubling the size of the binder doubles the work for a linear scan, but only adds **one single extra step** to a halving search. Notice the catch: halving only works when the pages are **sorted**!

## Pseudocode Before Code

Professional engineers rarely jump straight into syntax. First, they sketch the plan in **pseudocode**—short, numbered lines in plain English (or Japanese):

```text
1. Start with steps = 0.
2. While pages is greater than 1:
       Cut pages in half (dropping any remainder).
       Add 1 to steps.
3. Return steps.
```

Read it out loud. Could a friend follow those three sentences with paper and pencil? If yes, translating it to Python is nearly automatic:

```python
def halving_steps(pages):
    steps = 0
    while pages > 1:
        pages = pages // 2
        steps = steps + 1
    return steps
```

Notice `//` is **integer division**: `1024 // 2` gives `512`, and `5 // 2` gives `2`.

## The Four Universal Building Blocks

Whether you snap visual puzzle blocks together in a beginner environment or write Python services at a big company, almost every algorithm is assembled from the same four building blocks:

```text
+--------------------+---------------------------------------------+
| Building Block     | Python Example                              |
+--------------------+---------------------------------------------+
| Variable (box)     | steps = 0                                   |
| Function (tool)    | def ticket_price(age): ...                  |
| Conditional (fork) | if age < 6: return 0                        |
| Loop (repeat)      | while pages > 1: ...                        |
+--------------------+---------------------------------------------+
```

Together, these let you practice **abstraction**: wrapping a neat idea inside a named function so the rest of your program can simply call `ticket_price(12)` without re-reading every rule inside it.

## Worked Trace: Counting Halvings and Building Lists

Whenever code surprises you, draw a tiny trace table—one row per loop turn. Let us trace `halving_steps(10)`:

| Moment | `pages` | `pages > 1`? | `steps` |
| --- | ---: | --- | ---: |
| Before loop | 10 | True | 0 |
| After turn 1 | 5 | True | 1 |
| After turn 2 | 2 | True | 2 |
| After turn 3 | 1 | False (stop!) | 3 |

The function returns `3`. For `pages = 1` or `pages = 0`, the condition `pages > 1` is `False` right away, so the loop runs zero times and returns `0`.

## Common Mistakes to Watch Out For

1. **Broad condition before narrow condition**: In `ticket_price(age)`, writing `if age < 18:` before `if age < 6:` means a 4-year-old matches `< 18` first and gets charged `800` instead of `0`. Always check the tightest rule first.
2. **Off-by-one loop condition**: Writing `while pages >= 1:` instead of `while pages > 1:` runs one extra useless division (`1 // 2 -> 0`) and returns a step count that is 1 too high.
3. **Forgetting to update the loop variable**: A `while start > 0:` loop that forgets `start = start - 1` never terminates!
4. **Assuming halving works on unsorted data**: Throwing away half the binder only stays safe when items are sorted in order.

## ポイント要約（日本語）

- **コンピュータサイエンスの本質**：どんな問題も **Input（入力）→ Algorithm（手順）→ Output（出力）** の箱として整理し、機械でも迷わず実行できる手順に落とすこと。
- **線形探索と半減探索**：整列された 1,024 ページから目的のページを探すとき、端から1枚ずつめくると最大 **1,024回**、毎回半分に絞り込むと最大 **10回** で見つかる。規模が2倍になっても半減探索は **+1回** しか増えない。
- **擬似コードが先、Pythonは後**：まず普通の言葉で手順を書き、動きに納得してからコードに置き換える。
- **4つの共通ブロック**：**変数（箱）**・**関数（部品）**・**条件分岐（fork）**・**繰り返し（loop）** の組み合わせで、ほとんどのプログラムは作られている。
- **境界値の注意点**：`if` / `elif` は上から最初に当てはまった枝だけが実行されるため、条件は狭い順（`age < 6` → `age < 18`）に書く。また `while pages > 1:` と `>= 1` の1回ズレ（オフバイワン）に注意する。
