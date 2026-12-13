# Hands-on: Birthday collision probability

Save this script as `collisions.py` in a scratch directory and run `python3 collisions.py`.

```python
def collision_prob(people, days=365):
    p_unique = 1.0
    for i in range(people):
        p_unique *= (days - i) / days
    return round(1.0 - p_unique, 4)

print("n=10:", collision_prob(10))
print("n=23:", collision_prob(23))
print("n=50:", collision_prob(50))
```

Expected output:

```text
n=10: 0.1169
n=23: 0.5073
n=50: 0.9704
```

Change `days` to `256` (an 8-bit hash) and check how many keys it takes to pass 0.50 collision probability.
