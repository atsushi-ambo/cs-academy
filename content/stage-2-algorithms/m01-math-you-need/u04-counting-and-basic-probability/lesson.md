# Counting and basic probability

Counting lets you measure the size of a problem space before writing code.
Probability lets you reason about collisions, retries, and average-case
algorithm performance.

## 1. Sum and product rules

- **Rule of sum**: `m` ways to do A **or** `n` disjoint ways to do B gives `m + n` choices.
- **Rule of product**: `m` ways to do step 1 **and then** `n` ways to do step 2 gives `m * n` choices.

## 2. Permutations and combinations

- **Permutations** `P(n, k) = n! / (n - k)!` count *ordered* selections of `k` distinct items from `n`.
- **Combinations** `C(n, k) = n! / (k! (n - k)!)` count *unordered* subsets of size `k`.

Computing `C(n, k)` iteratively as `result = result * (n - k + i) // i` for `i = 1..k` stays exact in Python integers without overflow or floating-point loss.

## 3. Complement rule and independence

If trials are independent and each succeeds with probability `p`:

```python
p_none = (1 - p) ** trials
p_at_least_one = 1 - p_none
```

This pattern appears everywhere in reliability engineering (redundant servers,
retry loops) and hashing (collision probability).

## 4. Expected value

The **expected value** of a discrete random variable is the probability-weighted
average of its outcomes:

```python
E[X] = sum(value * prob for value, prob in outcomes)
```
