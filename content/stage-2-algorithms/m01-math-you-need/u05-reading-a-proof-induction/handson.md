# Hands-on: Invariant and counterexample check

Save this script as `invariant_demo.py` in a scratch directory and run `python3 invariant_demo.py`.

```python
total = 0
for i in range(1, 11):
    total += 2 * i - 1
    assert total == i * i, f"Invariant broke at {i}"

print("Verified odd sum up to 10:", total)
print("Euler polynomial at n=40:", 40 * 40 + 40 + 41, "divisible by 41:", (40 * 40 + 40 + 41) % 41 == 0)
```

Expected output:

```text
Verified odd sum up to 10: 55? No -> 100
```

Wait—run it and confirm it actually prints:

```text
Verified odd sum up to 10: 100
Euler polynomial at n=40: 1681 divisible by 41: True
```

Then try changing `2 * i - 1` to `i` and updating the assertion to `total == i * (i + 1) // 2`.
