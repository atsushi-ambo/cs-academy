# Solutions

## `pack_snowflake`

Validate each field against its bit-width bounds (`41`, `5`, `5`, `12` bits), then combine them with left-shifts and bitwise OR. Runs in O(1) time.

## `unpack_snowflake`

Right-shift to align each field at bit 0 and mask with `0x1F` (5 bits) or `0xFFF` (12 bits). Add `epoch_ms` back to restore the wall-clock timestamp. Runs in O(1) time.

## `next_snowflake`

Detect clock rollback (`now_ms < last_ms`), increment `sequence` within the same millisecond (raising on overflow at 4096), or reset `sequence = 0` on a new millisecond before delegating to `pack_snowflake`. Runs in O(1) time.

## Next practice

- Serialize Snowflake IDs as strings for JavaScript clients (53-bit IEEE-754 precision limit)
- Compare Snowflake with UUIDv7 (RFC 9562)
