# Data encoding and schema evolution (Protobuf, Avro)

## Why this matters

Services rarely deploy simultaneously, and historical data stays on disk or in event logs for years.
Choosing a compact binary format and following strict schema-evolution rules lets you deploy rolling upgrades without breaking readers or corrupting stored records.

## Protobuf vs Avro on the wire

```text
Protobuf:  [tag=1, varint(150)] [tag=2, len=3, "ada"]   -> tags identify fields
Avro:      [varint(150)] [len=3, "ada"]                 -> writer schema + reader schema resolve by name
```

- **Protobuf** embeds field tags on the wire; unknown tags are skipped (forward compatible) and missing tags use defaults (backward compatible).
- **Avro** keeps payloads even smaller by omitting tags and resolving differences between the writer schema and reader schema by field name.

## Example

```python
def encode_varint(n):
    out = []
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return out

print(encode_varint(150))
```

This prints `[150, 1]`. Each byte carries 7 payload bits; bit 7 (`0x80`) signals whether another byte follows.

## Common mistakes

- Reusing a deleted Protobuf field tag number for a different field, which causes old records to decode as corrupted values.
- Adding a new required field without a default value, breaking backward compatibility with historical data.
- Dropping a field that older running services still require, breaking forward compatibility during rolling deploys.

## At work

- Always mark removed Protobuf field numbers `reserved` in `.proto` files and run automated breaking-change checks (e.g., `buf breaking`) in CI.
- Store Avro schema IDs in a Schema Registry so Kafka consumers can fetch the exact writer schema for every message.
- Test new readers against fixtures captured from the previous release before rolling out.

## Summary

Rolling upgrades require both backward and forward compatibility; Protobuf achieves this with immutable field tags and varints, while Avro achieves it by pairing writer and reader schemas by field name.

### Model answer

Backward compatibility means new code can read data written by older code, while forward compatibility means old code can read data written by newer code. Protobuf encodes numeric field tags in each message so old readers can skip unknown tags, as long as tag numbers are never reused. Avro omits tags from the payload and instead pairs a writer schema with a reader schema at decode time, matching fields by name and filling defaults for newly added fields.
