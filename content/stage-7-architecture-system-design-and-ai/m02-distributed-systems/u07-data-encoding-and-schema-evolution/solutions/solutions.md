# Solutions

## `encode_varint`

Each iteration extracts 7 low bits (`n & 0x7F`), sets the continuation flag (`| 0x80`) while `n >= 0x80`, and shifts `n` right by 7 bits.
The final byte has its continuation bit cleared. For an integer `n`, time and output size are O(log n) bytes.

## `decode_tagged_record`

Pre-populating `record` with schema defaults ensures backward compatibility, and ignoring unknown tags ensures forward compatibility.
With `s` schema fields and `w` wire fields, time is O(s + w) and space is O(s).

## `resolve_avro_record`

Mapping `writer_schema` to `raw_values` with `zip` and projecting onto `reader_schema` with default fallbacks resolves schema evolution purely by field name.
With `w` writer fields and `r` reader fields, time is O(w + r) and space is O(w + r).

## Next practice

- Implement ZigZag encoding (`(n << 1) ^ (n >> 63)`) so small negative integers encode compactly as varints
- Add wire-type validation when decoding Protobuf tags
- Support Avro field aliases when renaming a column across versions
