# Reading a proof: induction

How do you know an algorithm or formula works for *every* input, not just the
10 test cases you tried? **Induction** is the main proof technique in computer
science.

## 1. Structure of an induction proof

To prove a statement `P(n)` for all integers `n >= b`:

1. **Base case**: Prove `P(b)` directly.
2. **Inductive hypothesis**: Assume `P(k)` is true for an arbitrary `k >= b`.
3. **Inductive step**: Using `P(k)`, prove `P(k + 1)`.

Example: prove `1 + 3 + ... + (2n - 1) = n^2` for `n >= 1`.

- Base case (`n = 1`): `1 = 1^2`.
- Inductive step: assume `1 + 3 + ... + (2k - 1) = k^2`. Add the next odd
  number `2k + 1` to both sides: `k^2 + 2k + 1 = (k + 1)^2`. Done!

## 2. Why examples are not proofs

The polynomial `f(n) = n^2 + n + 41` produces prime numbers for every `n` from
`0` to `39`—forty consecutive hits. Yet at `n = 40`, `f(40) = 1681 = 41 * 41`
is composite. A single **counterexample** disproves a universal claim.

## 3. Loop invariants and strong induction

- A **loop invariant** is induction applied to a loop: true before the loop
  (base case), preserved by each iteration (inductive step), and implies the
  answer when the loop stops.
- **Strong induction** assumes `P(m)` for all `m < n` and proves `P(n)`. This
  proves recursive algorithms such as binary search and merge sort correct.
