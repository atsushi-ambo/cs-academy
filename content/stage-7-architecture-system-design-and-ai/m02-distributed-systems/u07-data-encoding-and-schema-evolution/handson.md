# Hands-on · test varint encoding and schema resolution

This is optional. Run a small Python script in your terminal to inspect varint byte lengths and Avro writer/reader resolution.

```sh
python3 - <<'EOF'
def encode_varint(n):
    out = []
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return out

for num in (0, 127, 128, 300, 16384):
    enc = encode_varint(num)
    print(f"{num:>5} -> {enc} ({len(enc)} bytes)")

writer_schema = ["id", "email", "deprecated_note"]
raw_values = [42, "ada@example.com", "old"]
reader_schema = {"id": 0, "email": "", "plan": "starter"}
written = dict(zip(writer_schema, raw_values))
resolved = {k: written.get(k, d) for k, d in reader_schema.items()}
print("resolved:", resolved)
EOF
```

Expect:

```text
    0 -> [0] (1 bytes)
  127 -> [127] (1 bytes)
  128 -> [128, 1] (2 bytes)
  300 -> [172, 2] (2 bytes)
16384 -> [128, 128, 1] (3 bytes)
resolved: {'id': 42, 'email': 'ada@example.com', 'plan': 'starter'}
```

- [ ] Run the script and verify how 127 takes 1 byte while 128 spills into 2 bytes.
- [ ] Confirm `deprecated_note` is dropped and `plan` receives its default value `'starter'`.
- [ ] Write a 5-line `decode_varint` function in the REPL to verify round-tripping `16384`.
