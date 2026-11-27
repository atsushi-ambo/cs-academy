# Exponents and logarithms: why log n is small

Doubling grows very fast. Halving shrinks very fast. A logarithm counts the halvings.

```
n:         1000  500  250  125   62   31   15    7    3    1
halvings:     0    1    2    3    4    5    6    7    8    9
```

Text description: start with 1000 and halve (floor) until 1. Nine halvings are needed, so the integer log base 2 of 1000 is 9.

**Example.** `2 ** 10` is 1,024. So 1,024 items need only 10 halvings, and a million items need 19.

```python
def halvings(n):
    count = 0
    while n > 1:
        n = n // 2
        count = count + 1
    return count
```

**Common mistakes.**
- Writing `2 * 10` when you mean `2 ** 10`.
- Counting digits with a loop that stops at `n > 1` instead of `n > 0`, or forgetting that 0 has one digit.
- Using `<=` where `<` is needed in a doubling loop, which gives one extra step at exact powers of two.
- Expecting `math.log2` to return an integer. It returns a float, such as 9.96 for 1000.

**Real work.**
- Binary search on a sorted list of n items needs at most about log₂ n + 1 probes.
- A balanced tree with n nodes has height about log₂ n.
- Disk sizes, buffers and hash tables often double, so you count doublings with a logarithm.

**Summary.** `2 ** n` doubles n times. `log₂ n` counts halvings. If n doubles, log₂ n goes up by only 1,
so algorithms that take O(log n) steps stay fast even for huge inputs.
