# Floating point surprises

Floats store numbers in binary, so many decimal fractions are only approximate. Money and equality checks need extra care.

```
0.1 in binary = 0.0001100110011001100...   (repeats forever)
float keeps 52 bits of fraction -> stores the nearest value
0.1 + 0.2 -> 0.30000000000000004
```

Text description: the binary form of 0.1 never ends, so the 64-bit float must cut it. The stored number is a hair off, and two such errors add up to a visible difference.

**Example.**

```python
import math
from decimal import Decimal

print(0.1 + 0.2 == 0.3)                      # False
print(math.isclose(0.1 + 0.2, 0.3))          # True
print(Decimal("0.1") + Decimal("0.2"))       # 0.3
print(round(19.99 * 100))                    # 1999 (int() would give 1998)
```

**Common mistakes.**
- Comparing floats with `==`. Use `math.isclose` or `abs(a - b) <= tolerance`.
- Using `int(price * 100)`. It cuts off the part after the dot and can lose a cent. Use `round`.
- Creating `Decimal(0.1)` from a float. Create it from the text `Decimal("0.1")`.
- Using `math.isclose(x, 0.0)` without `abs_tol`. A tiny number is never relatively close to zero.
- Expecting `nan == nan` to be True. A nan is not equal to anything.

**Real work.** Prices, tax and invoice totals are stored as whole cents or as Decimal. Latency averages and sensor readings are floats and are compared with a tolerance.
Whole-number IDs above 2 ** 53 must never pass through a float.

**Summary.** A float is a close guess, not an exact decimal. Compare with a tolerance, keep money as integer cents or Decimal from text,
and remember inf, nan and the 2 ** 53 limit.
