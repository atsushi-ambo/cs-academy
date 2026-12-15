# Hands-on · test causal buffering and total-order delivery

This is optional. Run a small Python script in your terminal to see out-of-order messages reordered causally and sequentially.

```sh
python3 - <<'EOF'
# Total order broadcast delivery with a gap at seq 3
incoming = [(2, "op2"), (1, "op1"), (4, "op4")]
pending = {seq: val for seq, val in incoming}
next_seq = 1
delivered = []
while next_seq in pending:
    delivered.append(pending.pop(next_seq))
    next_seq += 1
print("before seq 3:", delivered, "waiting:", pending)

pending[3] = "op3"
while next_seq in pending:
    delivered.append(pending.pop(next_seq))
    next_seq += 1
print("after seq 3: ", delivered, "waiting:", pending)
EOF
```

Expect:

```text
before seq 3: ['op1', 'op2'] waiting: {4: 'op4'}
after seq 3:  ['op1', 'op2', 'op3', 'op4'] waiting: {}
```

- [ ] Run the script and verify `op4` stays buffered until `op3` arrives.
- [ ] Verify that once `op3` arrives, both `op3` and `op4` drain in exact sequence order.
- [ ] Explain why two replicas receiving `incoming` in different orders still end up with the exact same `delivered` list.
