# Terminal Lab: RFC 1071 Checksums, Reassembly, and Go-Back-N

Use `python3` in your terminal to verify the classic RFC 1071 test vector, inspect stream reassembly with overlaps and clamping, and compare Go-Back-N window sizes under packet loss.

## Step 1: Verify RFC 1071 checksum and bit-flip detection

```sh
python3 - <<'EOF'
def internet_checksum(data):
    raw = bytes(data)
    if len(raw) % 2 == 1:
        raw += b"\x00"
    total = sum((raw[i] << 8) | raw[i + 1] for i in range(0, len(raw), 2))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF

vector = bytes([0x00, 0x01, 0xf2, 0x03, 0xf4, 0xf5, 0xf6, 0xf7])
tag = internet_checksum(vector)
wire = vector + tag.to_bytes(2, "big")
flipped = bytes([wire[0] ^ 0x04]) + wire[1:]

print(f"checksum(vector) = 0x{tag:04x}")
print(f"verify(clean)    = 0x{internet_checksum(wire):04x}")
print(f"verify(flipped)  = 0x{internet_checksum(flipped):04x}")
EOF
```

Expected output:

```text
checksum(vector) = 0x220d
verify(clean)    = 0x0000
verify(flipped)  = 0xfbff
```

## Step 2: Inspect stream reassembly and Go-Back-N retransmissions

```sh
python3 - <<'EOF'
def reassemble(segments, capacity):
    buf = {}
    for idx, text in segments:
        start = max(0, idx)
        end = min(capacity, idx + len(text))
        for pos in range(start, end):
            buf[pos] = text[pos - idx]
    i = 0
    while i < capacity and i in buf:
        i += 1
    return "".join(buf[k] for k in range(i)), sum(1 for k in buf if k >= i)

def gbn(total_packets, window_size, drop_once):
    drops = {p for p in drop_once if 0 <= p < total_packets}
    base = 0
    tx = 0
    while base < total_packets:
        end = min(base + window_size, total_packets)
        tx += end - base
        next_base = end
        for pkt in range(base, end):
            if pkt in drops:
                drops.remove(pkt)
                next_base = pkt
                break
        base = next_base
    return tx

print("step1:", reassemble([(2, "cde"), (6, "ghi")], 8))
print("step2:", reassemble([(2, "cde"), (6, "ghi"), (0, "abc")], 8))
for w in [1, 2, 4, 6]:
    print(f"GBN window={w}: tx={gbn(8, w, {1, 4})}")
EOF
```

## Step 3: 壊して観察する (Break and observe)

1. In Step 1, replace the `while total >> 16:` loop with `total = total & 0xFFFF` and rerun. Confirm that `verify(clean)` is no longer `0x0000`!
2. In Step 2, remove `break` from the `if pkt in drops:` block and compare `GBN window=4` and `GBN window=6`. Why does removing `break` undercount retransmissions?

## Checklist

- [ ] You verified `0x220d` on the RFC 1071 vector and `0x0000` on clean verification.
- [ ] You observed `verify(clean)` fail when carry folding was removed.
- [ ] You saw why a larger Go-Back-N window wastes more retransmissions on loss.
