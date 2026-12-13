# Hands-on · pack and inspect a 64-bit Snowflake ID

This is optional. Run Python 3 in your terminal to pack a Snowflake ID and print its 64-bit binary layout.

```sh
python3 -c '
epoch = 1704067200000
delta = 1000
dc = 5
machine = 12
seq = 7
sf = (delta << 22) | (dc << 17) | (machine << 12) | seq
print("id:", sf)
print("bin:", format(sf, "064b"))
print("unpacked:", (sf >> 22) + epoch, (sf >> 17) & 0x1F, (sf >> 12) & 0x1F, sf & 0xFFF)
'
```

Expect the unpacked tuple to match `1704067201000 5 12 7`.

- [ ] Run the snippet and locate the 5-bit datacenter and 12-bit sequence segments in the binary string.
- [ ] Increase `delta` by 1 and verify that the integer value increases even if `seq` drops back to `0`.
