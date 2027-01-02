# Higher-Order Abstractions, Currying, and Tree Recursion

In UC Berkeley's **CS 61A**, one of the biggest mental shifts is realizing that *functions are data*. You can place functions inside lists, pass them into other functions, and manufacture new functions on demand. Combined with **tree recursion**, a few crisp lines of Python can describe data pipelines, combinatorial counts, and arbitrary nested structures with remarkable clarity.

## 1. Higher-Order Functions and Function Composition

A **higher-order function** either accepts a function as an argument or returns a function as its result. In everyday software engineering—web middleware, image filters, ETL data cleaning, compiler passes—you constantly chain small single-purpose transformations into a **pipeline**.

```text
   input x        f1           f2           f3        output
  ---------> [ strip ] -> [ lower ] -> [ title ] --------->
```

Notice the reading direction:
- In math textbooks, `(g ∘ f)(x)` means `g(f(x))` (right-to-left).
- In Python pipelines, `compose_pipeline([f1, f2, f3])(x)` usually runs **left-to-right**: `f3(f2(f1(x)))`.

What should happen when `funcs` is empty (`[]`)? Just as the sum of zero numbers is `0` and the product of zero numbers is `1`, the composition of zero functions is the **identity function**: a function that returns its input untouched.

```python
def compose_pipeline(funcs):
    stages = tuple(funcs)

    def apply(value):
        for fn in stages:
            value = fn(value)
        return value

    return apply
```

Saving `stages = tuple(funcs)` is a subtle but important defensive habit. If a caller passes a generator (which can only be iterated once) or mutates their original list after calling `compose_pipeline(funcs)`, your returned pipeline keeps working predictably every time you invoke it.

## 2. Currying and Partial Application

**Currying** converts a multi-argument function into a chain of single-argument functions. **Partial application** fixes some arguments early to create a specialized helper:

```text
make_multiplier(factor)  --->  returns function(x): x * factor
       |
       +-- factor = 3  --->  triple(x)  --->  triple(7) == 21
```

Why is this so useful with pipelines? Because a pipeline expects single-argument stages `f(x)`! If your helper takes two arguments—say `clamp(low, x)` or `replace_char(old, new, text)`—currying turns `clamp_min(5)` into a clean one-argument function ready to drop straight into `compose_pipeline([...])` or `map(...)`.

## 3. Tree Recursion and Integer Partitions

When a function calls itself once, the call graph looks like a straight line. When it calls itself **two or more times**, it branches into a tree—this is **tree recursion**.

Consider **integer partitions**: how many ways can we write `total` as a sum of positive integers, each at most `max_part`? For example, `count_partitions(4, 2)` counts:

- `2 + 2`
- `2 + 1 + 1`
- `1 + 1 + 1 + 1`

So the answer is **3**. Notice how every valid partition belongs to one of two completely disjoint worlds:

```text
                      count_partitions(4, 2)
                       /                  \
           use 2 at least once         never use 2
                 /                          \
       count_partitions(2, 2)       count_partitions(4, 1)
           /          \                 /          \
   cp(0, 2)=1      cp(2, 1)        cp(3, 1)      cp(4, 0)=0
```

Because these two sets never overlap and cover every possibility:

- Branch 1 ("include `max_part`"): `count_partitions(total - max_part, max_part)` — `max_part` stays the same because we are allowed to reuse it.
- Branch 2 ("exclude `max_part`"): `count_partitions(total, max_part - 1)` — we permanently drop `max_part` from future choices.

The three **base cases** make the recursion airtight:
1. `total == 0`: return `1` (we hit the target exactly—one complete partition!).
2. `total < 0`: return `0` (we overshot the target—impossible).
3. `max_part <= 0`: return `0` (since `total > 0` after check #1, no positive parts remain to build it).

### Why Memoization Matters

Without **memoization**, the recursion tree recomputes the exact same `(remaining, limit)` pairs exponentially many times. For `total = 60, max_part = 60`, naive tree recursion performs millions of redundant calls and stalls. Adding a tiny local dictionary `memo = {}` inside `count_partitions` caches each subproblem the first time it finishes, shrinking the runtime from seconds to a fraction of a millisecond.

## 4. General Tree Traversal with Nested Dictionaries

Binary trees have at most two children, yet real-world hierarchies—HTML/XML documents, JSON API payloads, file directories, and dependency trees—have an arbitrary **branching factor**. A clean Python representation is:

```text
         {"value": 3}
          /        \
   {"value": 2}  {"value": 5}
                      |
                 {"value": 4}
```

Leaf nodes often omit the `"children"` key entirely, and an empty tree is represented as `None`. With the **recursive leap of faith**, you assume `tree_map_sum(child, fn)` already works for every smaller subtree:

- Base case: if `tree is None`, return `0`.
- Recursive step: return `fn(tree["value"])` plus the sum of `tree_map_sum(child, fn)` across `tree.get("children", ())`.

This pattern separates *traversal* (walking the tree structure) from *computation* (`fn`, which could square numbers, extract string lengths, or flag matching nodes). That separation is the heart of abstraction.

## Common Mistakes to Watch Out For

1. **Swapping composition order**: `f(g(x))` applies `g` first, not `f`. Remember Python evaluates inner parentheses before outer ones.
2. **Forgetting to snapshot iterables**: If `compose_pipeline` iterates directly over a generator passed as `funcs`, the pipeline only works on the first call and silently becomes the identity function on the second call.
3. **Returning `0` when `total == 0`**: In counting problems like `count_partitions`, zero remaining sum means success (`1`), not failure (`0`).
4. **Assuming every node has `"children"`**: Indexing `tree["children"]` directly raises `KeyError` on leaf nodes; use `tree.get("children", ())`.
5. **Skipping memoization on overlapping tree recursion**: Naive `count_partitions(50, 50)` blows up exponentially even though there are only a few thousand distinct `(total, max_part)` pairs.

## ポイント要約（日本語）

- **高階関数とパイプライン合成**：関数を値としてリストに入れ、左から右へ順番に適用する仕組みが `compose_pipeline` である。空リストを受け取ったときは入力をそのまま返す**恒等関数（identity function）**を返す。
- **イテレータの固定化**：引数 `funcs` がジェネレータだったり後から書き換えられたりしても壊れないよう、最初に `tuple(funcs)` でスナップショットを取っておく。
- **カリー化と部分適用**：複数引数の関数を1引数関数の連鎖に分解すると、パイプラインや `map` の各段にそのまま差し込める再利用可能な部品になる。
- **整数分割の木再帰**：「`max_part` を少なくとも1回使う枝 `(total - max_part, max_part)`」と「一切使わない枝 `(total, max_part - 1)`」に分けると、重複も漏れもなく数えられる。**`total == 0` は1通り成功なので `1`** を返す。
- **メモ化の威力**：木再帰は同じ部分問題を何度も計算しがちなので、関数内のローカル辞書 `memo` に結果を保存すれば大規模入力でも一瞬で終わる。
- **ネスト辞書木の走査**：子ノードの数が可変な木は `tree.get("children", ())` を使い、`None` なら `0` を返す基底ケースと組み合わせて `fn(value)` の総和を簡潔に書ける。
