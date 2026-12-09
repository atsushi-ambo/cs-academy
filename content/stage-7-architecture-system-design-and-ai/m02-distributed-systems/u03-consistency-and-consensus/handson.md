# Hands-on · test quorum overlap and majority elections

This is optional. Run the Python snippet below in your terminal to verify quorum overlap and majority thresholds.

```sh
python3 - <<'EOF'
from collections import Counter

# 1. Quorum overlap check
for n, r, w in [(5, 3, 3), (5, 2, 3), (3, 2, 2)]:
    print(f"N={n} R={r} W={w} -> strong quorum: {r + w > n}")

# 2. Lamport clock message exchange
a_clock, b_clock = 0, 0
a_clock += 1  # A sends msg
b_clock = max(b_clock, a_clock) + 1  # B receives msg
b_clock += 1  # B sends reply
a_clock = max(a_clock, b_clock) + 1  # A receives reply
print("final clocks:", a_clock, b_clock)

# 3. Election tally
votes = ["node-a", "node-b", "node-a", "node-a", "node-c"]
needed = 5 // 2 + 1
counts = Counter(votes)
winner = next((c for c, v in counts.items() if v >= needed), None)
print("winner:", winner)
EOF
```

Expect:

```text
N=5 R=3 W=3 -> strong quorum: True
N=5 R=2 W=3 -> strong quorum: False
N=3 R=2 W=2 -> strong quorum: True
final clocks: 4 3
winner: node-a
```

- [ ] Run the script and verify each line of output.
- [ ] Change one `"node-a"` vote to `"node-b"` and confirm `winner` becomes `None`.
- [ ] Check why a 4-node cluster has the same fault tolerance (1 crash) as a 3-node cluster.
