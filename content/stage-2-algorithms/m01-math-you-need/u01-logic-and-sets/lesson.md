# Logic and sets

Algorithms and proofs rely on precise statements about data. Boolean logic and
set theory give you a compact vocabulary for conditions, invariants, and
collections.

## 1. Propositions and implication

A **proposition** has a truth value (`True` or `False`). Besides `and`, `or`,
and `not`, mathematics uses **implication** (`p -> q`, "if `p` then `q`"):

| `p` | `q` | `p -> q` (`(not p) or q`) |
| --- | --- | --- |
| `False` | `False` | `True` |
| `False` | `True` | `True` |
| `True` | `False` | `False` |
| `True` | `True` | `True` |

An implication is a contract: "whenever `p` holds, `q` must also hold." If `p`
is false, the contract was never violated, so `p -> q` is **vacuously true**.

## 2. De Morgan's laws

When you push `not` inside parentheses, `and` and `or` swap:

```python
not (a and b)  ==  (not a) or (not b)
not (a or b)   ==  (not a) and (not b)
```

Forgetting to flip the operator is a classic bug in authentication checks and
`while` loop exit conditions.

## 3. Set operations

A **set** holds distinct elements without duplicates. Given two sets `A` and `B`:

- `A | B`: union (in `A` or `B`)
- `A & B`: intersection (in both `A` and `B`)
- `A - B`: difference (in `A` but not `B`)
- `A ^ B`: symmetric difference (in exactly one of `A`, `B`)
- `A <= B`: subset check (every element of `A` is in `B`)

## 4. Quantifiers in Python

- "For all `x` in `S`, `P(x)`" maps to `all(P(x) for x in S)`.
- "There exists `x` in `S` with `P(x)`" maps to `any(P(x) for x in S)`.

On an empty sequence, `all([])` is `True` and `any([])` is `False`.
